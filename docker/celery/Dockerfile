FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制后端代码和启动脚本
COPY backend/ .

ENV TZ=Asia/Shanghai

CMD ["/bin/bash", "/app/start_celery.sh"] 