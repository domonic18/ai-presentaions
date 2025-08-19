#!/bin/bash

# AI幻灯片助手系统 Docker 开发环境部署脚本
# 用法: ./deploy-dev.sh [start|stop|restart|build|logs|status|clean|health]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查Docker和Docker Compose
check_docker() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi

    if ! command -v docker-compose &> /dev/null; then
        log_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi

    # 检查Docker是否运行
    if ! docker info > /dev/null 2>&1; then
        log_error "Docker 未运行，请先启动 Docker"
        exit 1
    fi

    log_info "Docker 和 Docker Compose 检查通过"
}

# 清理docker缓存
clean_docker_cache() {
    log_info "清理Docker缓存..."
    docker system prune -a -f
    log_success "Docker缓存清理完成"
}

# 检查环境变量文件
check_env() {
    if [[ ! -f "${PROJECT_ROOT}/.env" ]]; then
        log_warning ".env 文件不存在，正在复制开发环境配置..."
        if [[ -f "${PROJECT_ROOT}/config/development.env" ]]; then
            cp "${PROJECT_ROOT}/config/development.env" "${PROJECT_ROOT}/.env"
            log_success "已复制 development.env 到 .env"
            log_warning "请根据需要编辑 .env 文件配置环境变量（如 OPENAI_API_KEY）"
        else
            log_error "找不到 config/development.env 文件"
            exit 1
        fi
    else
        log_info "环境变量文件检查通过"
    fi
}

# 创建必要的目录
setup_directories() {
    log_info "创建必要的目录..."
    
    directories=(
        "${PROJECT_ROOT}/workspace/db_data"
        "${PROJECT_ROOT}/workspace/redis_data"
        "${PROJECT_ROOT}/workspace/chroma_data"
        "${PROJECT_ROOT}/workspace/mlflow_data"
        "${PROJECT_ROOT}/workspace/log"
        "${PROJECT_ROOT}/workspace/uploads"
    )
    
    for dir in "${directories[@]}"; do
        if [[ ! -d "$dir" ]]; then
            mkdir -p "$dir"
            log_info "创建目录: $dir"
        fi
    done
    
    # 设置权限
    chmod -R 755 "${PROJECT_ROOT}/workspace"
    log_success "目录创建完成"
}

# 构建镜像
build_images() {
    log_info "构建Docker镜像..."
    cd "${PROJECT_ROOT}"
    
    # 使用开发环境的docker-compose文件进行构建
    if [[ -f "docker-compose-dev.yml" ]]; then
        docker-compose -f docker-compose-dev.yml build --no-cache
    else
        log_error "找不到 docker-compose-dev.yml 文件"
        exit 1
    fi
    
    log_success "镜像构建完成"
}

# 启动服务
start_services() {
    log_info "启动AI幻灯片助手系统..."
    cd "${PROJECT_ROOT}"
    
    # 检查并创建目录
    setup_directories
    
    # 启动服务
    docker-compose -f docker-compose-dev.yml up -d
    
    # 等待服务启动
    log_info "等待服务启动..."
    sleep 15
    
    # 检查服务状态
    show_status
    
    log_success "AI幻灯片助手系统启动完成!"
    log_info "访问地址:"
    log_info "  - PostgreSQL: localhost:5432"
    log_info "  - Redis: localhost:6379"
    log_info "  - ChromaDB: http://localhost:8001"
    log_info "  - MLflow: http://localhost:5001"
    log_info ""
    log_info "📝 接下来："
    log_info "  1. 在VSCode中打开项目"
    log_info "  2. 使用F5或菜单启动后端调试"
    log_info "  3. 访问 http://localhost:8000/api/v1/docs 查看API文档"
}

# 停止服务
stop_services() {
    log_info "停止AI幻灯片助手系统..."
    cd "${PROJECT_ROOT}"
    docker-compose -f docker-compose-dev.yml down
    log_success "服务已停止"
}

# 重启服务
restart_services() {
    log_info "重启AI幻灯片助手系统..."
    stop_services
    sleep 3
    start_services
}

# 显示服务状态
show_status() {
    log_info "服务状态:"
    cd "${PROJECT_ROOT}"
    docker-compose -f docker-compose-dev.yml ps
}

# 显示日志
show_logs() {
    cd "${PROJECT_ROOT}"
    if [[ -n "${2:-}" ]]; then
        log_info "显示 ${2} 服务日志 (按 Ctrl+C 退出):"
        docker-compose -f docker-compose-dev.yml logs -f "${2}"
    else
        log_info "显示所有服务日志 (按 Ctrl+C 退出):"
        docker-compose -f docker-compose-dev.yml logs -f
    fi
}

# 清理所有数据
clean_all() {
    log_warning "这将删除所有容器、镜像和workspace数据!"
    log_warning "包括："
    log_warning "  - 所有Docker容器和镜像"
    log_warning "  - 数据库数据 (workspace/db_data)"
    log_warning "  - Redis数据 (workspace/redis_data)"
    log_warning "  - 向量数据库数据 (workspace/chroma_data)"
    log_warning "  - MLflow数据 (workspace/mlflow_data)"
    log_warning "  - 日志文件 (workspace/log)"
    log_warning "  - 上传文件 (workspace/uploads)"
    echo ""
    read -p "确定要继续吗? (输入 'yes' 确认): " confirm
    
    if [[ "$confirm" == "yes" ]]; then
        log_info "清理Docker资源..."
        cd "${PROJECT_ROOT}"
        
        # 停止并删除容器、网络、卷
        docker-compose -f docker-compose-dev.yml down -v --rmi all 2>/dev/null || true
        
        # 清理workspace数据
        log_info "清理workspace数据..."
        if [[ -d "${PROJECT_ROOT}/workspace" ]]; then
            rm -rf "${PROJECT_ROOT}/workspace"/*
            log_info "workspace数据已清理"
        fi
        
        # 重新创建基础目录
        setup_directories
        
        log_success "清理完成"
    else
        log_info "取消清理操作"
    fi
}

# 健康检查
health_check() {
    log_info "执行健康检查..."
    cd "${PROJECT_ROOT}"
    
    # 检查服务是否运行
    if ! docker-compose -f docker-compose-dev.yml ps | grep -q "Up"; then
        log_error "没有运行中的服务"
        return 1
    fi
    
    # 检查PostgreSQL
    if docker-compose -f docker-compose-dev.yml exec -T postgres pg_isready -U ai_ppt_user -d ai_ppt_db > /dev/null 2>&1; then
        log_success "PostgreSQL 服务健康"
    else
        log_error "PostgreSQL 服务不健康"
    fi
    
    # 检查Redis
    if docker-compose -f docker-compose-dev.yml exec -T redis redis-cli ping | grep -q "PONG"; then
        log_success "Redis 服务健康"
    else
        log_error "Redis 服务不健康"
    fi
    
    # 检查ChromaDB
    if curl -f http://localhost:8001/api/v1/heartbeat > /dev/null 2>&1; then
        log_success "ChromaDB 服务健康"
    else
        log_warning "ChromaDB 服务可能未完全启动"
    fi
    
    # 检查MLflow
    if curl -f http://localhost:5001 > /dev/null 2>&1; then
        log_success "MLflow 服务健康"
    else
        log_warning "MLflow 服务可能未完全启动"
    fi
}

# 显示帮助信息
show_help() {
    echo "AI幻灯片助手系统 Docker 开发环境部署脚本"
    echo ""
    echo "用法:"
    echo "  $0 [命令] [选项]"
    echo ""
    echo "命令:"
    echo "  start      - 启动所有服务"
    echo "  stop       - 停止所有服务"
    echo "  restart    - 重启所有服务"
    echo "  build      - 构建Docker镜像"
    echo "  logs       - 显示服务日志"
    echo "  status     - 显示服务状态"
    echo "  health     - 执行健康检查"
    echo "  clean      - 清理所有数据（危险操作）"
    echo "  help       - 显示此帮助信息"
    echo ""
    echo "日志选项:"
    echo "  logs [服务名]  - 显示指定服务的日志"
    echo "  可用服务名: postgres, redis, chroma, mlflow"
    echo ""
    echo "依赖要求:"
    echo "  - Docker (>= 20.10)"
    echo "  - Docker Compose (>= 2.0)"
    echo ""
    echo "示例:"
    echo "  $0 start                    # 启动所有服务"
    echo "  $0 logs postgres           # 查看PostgreSQL日志"
    echo "  $0 logs                    # 查看所有服务日志"
    echo "  $0 health                  # 执行健康检查"
    echo ""
    echo "注意:"
    echo "  - 首次运行请使用 'start' 命令初始化环境"
    echo "  - 清理操作会删除所有数据，请谨慎使用"
}

# 主函数
main() {
    case "${1:-help}" in
        start)
            check_docker
            check_env
            start_services
            ;;
        stop)
            check_docker
            stop_services
            ;;
        restart)
            check_docker
            restart_services
            ;;
        build)
            clean_docker_cache
            check_docker
            build_images
            ;;
        logs)
            check_docker
            show_logs "$@"
            ;;
        status)
            check_docker
            show_status
            ;;
        health)
            check_docker
            health_check
            ;;
        clean)
            check_docker
            clean_all
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 脚本入口
main "$@" 