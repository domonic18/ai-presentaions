#!/bin/bash

# AI幻灯片助手 - 开发环境启动脚本
# 用途：同时启动前端和后端开发服务器

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo -e "${BLUE}🚀 AI幻灯片助手开发环境启动脚本${NC}"
echo -e "${BLUE}====================================${NC}"

# 检查依赖
check_dependencies() {
    echo -e "${YELLOW}📋 检查依赖...${NC}"
    
    # 检查Python环境
    if ! command -v python &> /dev/null; then
        echo -e "${RED}❌ Python未安装${NC}"
        exit 1
    fi
    
    # 检查Node.js环境
    if ! command -v node &> /dev/null; then
        echo -e "${RED}❌ Node.js未安装${NC}"
        exit 1
    fi
    
    # 检查yarn/npm
    if ! command -v yarn &> /dev/null && ! command -v npm &> /dev/null; then
        echo -e "${RED}❌ yarn或npm未安装${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ 依赖检查通过${NC}"
}

# 启动后端服务
start_backend() {
    echo -e "${YELLOW}🔧 启动后端服务...${NC}"
    
    cd "$BACKEND_DIR"
    
    # 检查虚拟环境
    if [[ "$VIRTUAL_ENV" == "" ]]; then
        echo -e "${YELLOW}⚠️  建议激活Python虚拟环境${NC}"
    fi
    
    # 启动FastAPI服务器
    echo -e "${BLUE}📡 启动FastAPI服务器 (http://localhost:8000)${NC}"
    python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    
    # 等待服务器启动
    echo -e "${YELLOW}⏳ 等待后端服务启动...${NC}"
    for i in {1..30}; do
        if curl -s http://localhost:8000/ > /dev/null 2>&1; then
            echo -e "${GREEN}✅ 后端服务启动成功 (PID: $BACKEND_PID)${NC}"
            break
        fi
        sleep 1
        if [ $i -eq 30 ]; then
            echo -e "${RED}❌ 后端服务启动超时${NC}"
            kill $BACKEND_PID 2>/dev/null || true
            exit 1
        fi
    done
}

# 启动前端服务
start_frontend() {
    echo -e "${YELLOW}🔧 启动前端服务...${NC}"
    
    cd "$FRONTEND_DIR"
    
    # 安装依赖（如果需要）
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}📦 安装前端依赖...${NC}"
        if command -v yarn &> /dev/null; then
            yarn install
        else
            npm install
        fi
    fi
    
    # 启动Next.js开发服务器
    echo -e "${BLUE}🌐 启动Next.js开发服务器 (http://localhost:3000)${NC}"
    if command -v yarn &> /dev/null; then
        yarn dev &
    else
        npm run dev &
    fi
    FRONTEND_PID=$!
    
    echo -e "${GREEN}✅ 前端服务启动成功 (PID: $FRONTEND_PID)${NC}"
}

# 清理函数
cleanup() {
    echo -e "\n${YELLOW}🧹 清理进程...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo -e "${GREEN}✅ 后端服务已停止${NC}"
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo -e "${GREEN}✅ 前端服务已停止${NC}"
    fi
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

# 主函数
main() {
    check_dependencies
    start_backend
    start_frontend
    
    echo -e "\n${GREEN}🎉 开发环境启动完成！${NC}"
    echo -e "${BLUE}====================================${NC}"
    echo -e "${GREEN}📡 后端API: http://localhost:8000${NC}"
    echo -e "${GREEN}📚 API文档: http://localhost:8000/api/v1/docs${NC}"
    echo -e "${GREEN}🌐 前端应用: http://localhost:3000${NC}"
    echo -e "${BLUE}====================================${NC}"
    echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
    
    # 保持脚本运行
    wait
}

# 运行主函数
main 