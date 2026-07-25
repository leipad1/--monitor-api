"""API 路由 —— RESTful 接口"""
import json
import time
import numpy as np
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required
from werkzeug.security import generate_password_hash, check_password_hash

from .models import db, MonthlyMetric, AnomalyReport, User

api = Blueprint('api', __name__)


def _get_redis():
    """获取 Redis 连接（如果配置了 REDIS_URL）"""
    import redis as redis_lib
    url = current_app.config.get('REDIS_URL', '')
    if not url:
        return None
    try:
        return redis_lib.from_url(url, socket_connect_timeout=2)
    except Exception:
        return None


# ============================================================
#  认证
# ============================================================
@api.route('/login', methods=['POST'])
def login():
    """登录获取 JWT token。
    请求体: {"username": "...", "password": "..."}
    """
    data = request.get_json(silent=True) or {}
    username = data.get('username', '')
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': '用户名和密码不能为空'}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'error': '用户名或密码错误'}), 401

    token = create_access_token(identity=username)
    return jsonify({'token': token, 'username': username, 'role': user.role}), 200


# ============================================================
#  数据概览
# ============================================================
@api.route('/overview', methods=['GET'])
@jwt_required()
def overview():
    """返回所有月份的数据概览，支持 ?months=N 过滤最近 N 个月。
    有 Redis 时自动缓存 30 秒，减轻数据库压力。
    """
    months = request.args.get('months', type=int)

    # 尝试从 Redis 缓存读取
    redis = _get_redis()
    if redis:
        cache_key = f'overview:{months or "all"}'
        cached = redis.get(cache_key)
        if cached:
            redis.close()
            return jsonify(json.loads(cached)), 200

    # 缓存未命中，查数据库
    query = MonthlyMetric.query.order_by(MonthlyMetric.month)
    if months:
        query = query.limit(months)
    rows = query.all()

    result = {
        'count': len(rows),
        'months': [r.to_dict() for r in rows],
        'from_cache': False,
    }

    # 写入缓存（30 秒过期）
    if redis:
        redis.setex(cache_key, 30, json.dumps(result, ensure_ascii=False))
        redis.close()

    return jsonify(result), 200


# ============================================================
#  单月详情
# ============================================================
@api.route('/months/<string:month>', methods=['GET'])
@jwt_required()
def get_month(month):
    """查询某个指定月份的数据"""
    row = MonthlyMetric.query.filter_by(month=month).first()
    if not row:
        return jsonify({'error': f'月份 {month} 不存在'}), 404
    return jsonify(row.to_dict()), 200


# ============================================================
#  异常检测
# ============================================================
@api.route('/detect', methods=['POST'])
@jwt_required()
def run_detection():
    """运行异常检测。基于历史数据的均值 ±2σ 判断每个月份是否异常。
    请求参数（可选）: {"sigma": 2.0, "seed_data": [...]}
    """
    data = request.get_json(silent=True) or {}
    sigma_mult = data.get('sigma', 2.0)

    rows = MonthlyMetric.query.order_by(MonthlyMetric.month).all()
    if len(rows) < 3:
        return jsonify({'error': '数据不足，至少需要 3 个月的数据'}), 400

    sales = np.array([r.total_sales for r in rows])
    mu, std = sales.mean(), sales.std()

    reports = []
    for r in rows:
        is_anomaly = (r.total_sales > mu + sigma_mult * std) or \
                     (r.total_sales < mu - sigma_mult * std)
        direction = ''
        if r.total_sales > mu + sigma_mult * std:
            direction = 'up'
        elif r.total_sales < mu - sigma_mult * std:
            direction = 'down'

        r.is_anomaly = bool(is_anomaly)
        r.anomaly_direction = direction

        if is_anomaly:
            # 维度贡献度：从正常月份算各维度占比，异常月实际值减去期望
            normal_rows = [x for x in rows if x.month != r.month]
            normal_mean = np.mean([x.total_sales for x in normal_rows])
            # 用一个简化版——日维度占比（此处用客单价的变动比例代表）
            contribution = r.total_sales - normal_mean

            report = AnomalyReport(
                month=r.month,
                total_sales=r.total_sales,
                baseline_mean=float(mu),
                baseline_std=float(std),
                root_cause='总消费' if direction == 'down' else '总消费',
                contribution=float(contribution),
                detail=f'异常方向: {direction}, '
                       f'偏差: {r.total_sales - mu:.1f} '
                       f'({(r.total_sales - mu) / std:.1f}σ)',
            )
            db.session.add(report)
            reports.append(report.to_dict())

    db.session.commit()

    return jsonify({
        'mu': float(mu),
        'sigma': float(std),
        'range': [float(mu - sigma_mult * std), float(mu + sigma_mult * std)],
        'anomaly_count': len(reports),
        'anomalies': reports,
    }), 200


# ============================================================
#  检测报告
# ============================================================
@api.route('/reports', methods=['GET'])
@jwt_required()
def list_reports():
    """列出所有异常检测报告"""
    rows = AnomalyReport.query.order_by(AnomalyReport.month).all()
    return jsonify({
        'count': len(rows),
        'reports': [r.to_dict() for r in rows],
    }), 200


@api.route('/reports/<int:report_id>', methods=['GET'])
@jwt_required()
def get_report(report_id):
    """查询单份检测报告"""
    row = AnomalyReport.query.get(report_id)
    if not row:
        return jsonify({'error': f'报告 ID={report_id} 不存在'}), 404
    return jsonify(row.to_dict()), 200


# ============================================================
#  健康检查
# ============================================================
@api.route('/health', methods=['GET'])
def health():
    """健康检查，不需要认证"""
    return jsonify({'status': 'ok', 'time': datetime.now(timezone.utc).isoformat()}), 200
