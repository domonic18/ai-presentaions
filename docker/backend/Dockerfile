FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制后端代码
COPY backend/ .

# 设置时区
ENV TZ=Asia/Shanghai

# 端口
EXPOSE 8080

# 启动FastAPI
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"] 