# Monitor API — 数据监控平台后端

用 Flask 写的数据监控 RESTful API，支持 JWT 认证、异常检测、报告查询。Docker Compose 一键启动 Flask + MySQL + Redis。

## 技术栈

- **Web 框架**: Flask 3.x
- **认证**: Flask-JWT-Extended (JWT Bearer Token)
- **数据库**: MySQL 8.0 / SQLite（开发） + Flask-SQLAlchemy ORM
- **缓存**: Redis 7（概览接口自动缓存 30s）
- **容器化**: Docker + Docker Compose（3 个服务编排）
- **测试**: pytest（11 个测试用例）
- **Python**: 3.12

## 快速启动

### 方式 1: Docker Compose（推荐，一键启动）

```bash
docker-compose up -d
```

自动启动 Flask + MySQL + Redis 三个服务，`docker-compose down` 关闭。

### 方式 2: 本地开发（SQLite）

```bash
pip install -r requirements.txt
python seed.py
python run.py
```

# 2. 初始化数据库
python seed.py

# 3. 启动服务
python run.py

# 4. 测试
# 先用 Postman 导入 postman_collection.json
# 或命令行测试：
curl -X POST http://localhost:5000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

## 默认用户

| 用户名 | 密码 | 角色 |
|--------|------|------|
| admin | admin123 | admin |
| viewer | viewer123 | viewer |

## 运行测试

```bash
cd tests
pytest test_api.py -v
```

## 项目结构

```
monitor-api/
├── run.py                  # 启动入口
├── config.py               # 配置（开发/测试）
├── seed.py                 # 初始化数据库
├── requirements.txt
├── postman_collection.json # Postman 接口集合
├── app/
│   ├── __init__.py         # 应用工厂
│   ├── models.py           # 数据模型（SQLAlchemy）
│   └── routes.py           # 全部 API 路由
└── tests/
    └── test_api.py         # 13 个接口测试用例
```

## 设计决策

- **为什么用 SQLite**：项目规模小，零配置，clone 下来直接跑。生产环境可换成 PostgreSQL/MySQL
- **为什么用 JWT**：无状态认证，适合前后端分离的 API 服务
- **异常检测逻辑**：均值 ± N·σ（默认 N=2），前端可传参 `{"sigma": 3.0}` 调整灵敏度
- **为什么不用 Blueprint 的 error_handler**：目前错误场景简单，直接 return jsonify + 状态码即可
