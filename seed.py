"""填充初始数据 —— 包含一个异常月份，方便测试异常检测"""
from app import create_app
from app.models import db, MonthlyMetric, User
from werkzeug.security import generate_password_hash

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    # 月度数据（3月是异常月）
    records = [
        ('2024-01', 6571, 26.3, 250),
        ('2024-02', 6208, 26.3, 236),
        ('2024-03', 4888, 20.0, 245),   # 异常 — 运营故障
        ('2024-04', 6451, 27.1, 238),
        ('2024-05', 6387, 25.1, 254),
        ('2024-06', 6567, 27.2, 241),
        ('2024-07', 6060, 24.8, 244),
    ]
    for month, sales, avg, orders in records:
        db.session.add(MonthlyMetric(
            month=month, total_sales=sales, avg_sales=avg, order_count=orders
        ))

    # 默认用户
    db.session.add(User(
        username='admin',
        password_hash=generate_password_hash('admin123'),
        role='admin',
    ))
    db.session.add(User(
        username='viewer',
        password_hash=generate_password_hash('viewer123'),
        role='viewer',
    ))

    db.session.commit()
    print('[OK] 数据库已初始化：7 条月度指标 + 2 个用户 (admin/viewer)')
