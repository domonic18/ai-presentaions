# 使用更轻量的基础镜像
FROM python:3.11-slim

# 设置环境变量避免交互式安装
ENV DEBIAN_FRONTEND=noninteractive
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV TZ=Asia/Shanghai

# 使用国内镜像源并优化apt安装（兼容性更好的方式）
RUN echo "deb https://mirrors.aliyun.com/debian/ bullseye main" > /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian/ bullseye-updates main" >> /etc/apt/sources.list && \
    echo "deb https://mirrors.aliyun.com/debian-security bullseye-security main" >> /etc/apt/sources.list && \
    apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        g++ \
        libffi-dev \
        libssl-dev \
        && apt-get clean \
        && rm -rf /var/lib/apt/lists/* \
        && rm -rf /tmp/*

# 设置pip配置使用国内源
RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

WORKDIR /app

# 先安装pip工具，利用Docker层缓存
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# 复制依赖文件并安装（利用缓存层）
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# 复制后端代码
COPY backend/ .

# 端口
EXPOSE 8080

# 启动FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"] 