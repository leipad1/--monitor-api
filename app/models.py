"""数据模型"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()


class MonthlyMetric(db.Model):
    """月度指标汇总"""
    __tablename__ = 'monthly_metrics'

    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(7), nullable=False, index=True)       # '2024-03'
    total_sales = db.Column(db.Float, nullable=False)                  # 总消费
    avg_sales = db.Column(db.Float, nullable=False)                    # 客单价
    order_count = db.Column(db.Integer, nullable=False)                # 订单数
    is_anomaly = db.Column(db.Boolean, default=False)                  # 是否异常
    anomaly_direction = db.Column(db.String(10), default='')           # up / down
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'month': self.month,
            'total_sales': self.total_sales,
            'avg_sales': self.avg_sales,
            'order_count': self.order_count,
            'is_anomaly': self.is_anomaly,
            'anomaly_direction': self.anomaly_direction,
        }


class AnomalyReport(db.Model):
    """异常检测报告"""
    __tablename__ = 'anomaly_reports'

    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(7), nullable=False)
    total_sales = db.Column(db.Float, nullable=False)
    baseline_mean = db.Column(db.Float, nullable=False)
    baseline_std = db.Column(db.Float, nullable=False)
    root_cause = db.Column(db.String(100), default='')
    contribution = db.Column(db.Float, default=0.0)
    detail = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'month': self.month,
            'total_sales': self.total_sales,
            'baseline_mean': self.baseline_mean,
            'baseline_std': self.baseline_std,
            'root_cause': self.root_cause,
            'contribution': self.contribution,
            'detail': self.detail,
        }


class User(db.Model):
    """用户（用于 JWT 认证）"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='viewer')  # admin / viewer
