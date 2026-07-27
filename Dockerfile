FROM python:3.12-slim
WORKDIR /app
# 安装系统依赖（MySQL 客户端库需要）
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev build-essential pkg-config \
    && rm -rf /var/lib/apt/lists/*
# 先复制依赖文件，利用 Docker 缓存层
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# 复制应用代码
COPY . .
EXPOSE 5000
# 启动：先 seed 数据库，再启动 Flask
CMD ["sh", "-c", "python seed.py && python run.py"] # 启动：先 seed 数据库，再启动 Flask
