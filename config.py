"""应用配置 — 支持 SQLite(本地开发) / MySQL(Docker 生产) 切换"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# 数据库 URL：环境变量 > SQLite 默认值
# MySQL 格式: mysql+pymysql://user:password@host:port/dbname
DATABASE_URL = os.environ.get(
    'DATABASE_URL',
    f'sqlite:///{os.path.join(BASE_DIR, "data.db")}'
)

# Redis URL：环境变量 > 默认关闭
REDIS_URL = os.environ.get('REDIS_URL', '')


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-change-in-production')
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 小时

    # Redis（可选）
    REDIS_URL = REDIS_URL


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    REDIS_URL = ''  # 测试时不连 Redis
