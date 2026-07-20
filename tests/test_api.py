"""API 接口测试"""
import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, MonthlyMetric, User
from werkzeug.security import generate_password_hash


@pytest.fixture
def client():
    app = create_app('config.TestConfig')
    with app.app_context():
        db.create_all()
        # 种子数据
        db.session.add(User(
            username='test', password_hash=generate_password_hash('test123'), role='admin'
        ))
        db.session.add(MonthlyMetric(month='2024-01', total_sales=100, avg_sales=10, order_count=10))
        db.session.add(MonthlyMetric(month='2024-02', total_sales=200, avg_sales=20, order_count=10))
        db.session.add(MonthlyMetric(month='2024-03', total_sales=50, avg_sales=5, order_count=10))
        db.session.commit()
    with app.test_client() as c:
        yield c


def _login(client):
    r = client.post('/api/v1/login', json={'username': 'test', 'password': 'test123'})
    return r.get_json()['token']


# ---- 认证 ----
def test_login_success(client):
    r = client.post('/api/v1/login', json={'username': 'test', 'password': 'test123'})
    assert r.status_code == 200
    assert 'token' in r.get_json()


def test_login_wrong_password(client):
    r = client.post('/api/v1/login', json={'username': 'test', 'password': 'wrong'})
    assert r.status_code == 401


def test_login_missing_fields(client):
    r = client.post('/api/v1/login', json={})
    assert r.status_code == 400


# ---- 无需认证 ----
def test_health(client):
    r = client.get('/api/v1/health')
    assert r.status_code == 200
    assert r.get_json()['status'] == 'ok'


# ---- 需要认证 ----
def test_overview_without_token(client):
    r = client.get('/api/v1/overview')
    assert r.status_code == 401


def test_overview_with_token(client):
    token = _login(client)
    r = client.get('/api/v1/overview', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['count'] == 3


def test_overview_filter_months(client):
    token = _login(client)
    r = client.get('/api/v1/overview?months=2', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200
    assert len(r.get_json()['months']) == 2


def test_get_month_found(client):
    token = _login(client)
    r = client.get('/api/v1/months/2024-01', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200
    assert r.get_json()['month'] == '2024-01'


def test_get_month_not_found(client):
    token = _login(client)
    r = client.get('/api/v1/months/2099-12', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 404


def test_detect_anomaly(client):
    token = _login(client)
    r = client.post('/api/v1/detect', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200
    # 3 月的数据 50 偏低，可能被检出
    data = r.get_json()
    assert 'mu' in data
    assert 'anomalies' in data


def test_reports(client):
    token = _login(client)
    # 先检测
    client.post('/api/v1/detect', headers={'Authorization': f'Bearer {token}'})
    # 再查报告
    r = client.get('/api/v1/reports', headers={'Authorization': f'Bearer {token}'})
    assert r.status_code == 200
    assert r.get_json()['count'] >= 0
