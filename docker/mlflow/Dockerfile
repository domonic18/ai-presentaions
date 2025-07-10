FROM python:3.10-slim

# 安装curl用于健康检查
RUN apt-get update && apt-get install -y curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /mlflow

# 使用国内源安装mlflow
RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple --no-cache-dir mlflow

# 设置健康检查
HEALTHCHECK --interval=30s --timeout=10s --retries=3 CMD curl -f http://localhost:5001 || exit 1

# 暴露端口
EXPOSE 5001

# 启动MLflow服务
CMD ["mlflow", "server", "--host", "0.0.0.0", "--port", "5001", "--backend-store-uri", "file:///mlflow"] 