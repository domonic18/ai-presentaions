#!/bin/bash

# AI幻灯片助手开发环境启动脚本

set -e

echo "🚀 正在启动AI幻灯片助手开发环境..."

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker未运行，请先启动Docker"
    exit 1
fi

# 检查环境变量文件
if [ ! -f ".env" ]; then
    echo "📝 复制环境变量文件..."
    cp config/development.env .env
fi

# 创建必要的目录
echo "📁 创建工作目录..."
mkdir -p workspace/{db_data,redis_data,chroma_data,mlflow_data,log,uploads}

# 启动辅助服务
echo "🐳 启动辅助服务容器..."
docker-compose -f docker-compose-dev.yml up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
docker-compose -f docker-compose-dev.yml ps

echo "✅ 开发环境已启动！"
echo ""
echo "📋 服务信息："
echo "  - PostgreSQL: localhost:5432"
echo "  - Redis: localhost:6379"
echo "  - ChromaDB: localhost:8001"
echo "  - MLflow: http://localhost:5001"
echo ""
echo "📝 接下来："
echo "  1. 在VSCode中打开项目"
echo "  2. 使用F5或菜单启动后端调试"
echo "  3. 访问 http://localhost:8000/api/v1/docs 查看API文档" 