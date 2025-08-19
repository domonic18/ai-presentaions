# 使用更轻量的基础镜像
FROM python:3.10-slim

# 设置环境变量避免交互式安装
ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# 使用国内镜像源并优化apt安装（兼容性更好的方式）
RUN echo "deb https://mirrors.aliyun.com/debian/ bullseye main" > /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian/ bullseye-updates main" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian-security bullseye-security main" >> /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        curl \
        ca-certificates \
        && apt-get clean \
        && rm -rf /var/lib/apt/lists/* \
        && rm -rf /tmp/*

# 设置pip配置使用国内源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

# 设置工作目录
WORKDIR /mlflow

# 先安装mlflow依赖，利用Docker层缓存
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# 安装mlflow（利用缓存层）
RUN pip install --no-cache-dir mlflow

# 设置健康检查
HEALTHCHECK --interval=30s --timeout=10s --retries=3 CMD curl -f http://localhost:5001 || exit 1

# 暴露端口
EXPOSE 5001

# 启动MLflow服务
CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5001", "--backend-store-uri", "file:///mlflow"] 