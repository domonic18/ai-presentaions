#!/bin/bash

# AI幻灯片助手系统 数据库管理脚本
# 用法: ./database.sh [init|init-test|drop|drop-test|reset|reset-test|import|export|backup|status]

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 数据库配置
DB_CONTAINER="ai_ppt_postgres"
DB_USER="ai_ppt_user"
DB_NAME="ai_ppt_db"
DB_TEST_NAME="ai_ppt_test_db"
SQL_DIR="${PROJECT_ROOT}/init_data/sql"
BACKUP_DIR="${PROJECT_ROOT}/workspace/backups"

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

# 检查Docker容器是否运行
check_postgres_container() {
    if ! docker ps | grep -q "$DB_CONTAINER"; then
        log_error "PostgreSQL容器 '$DB_CONTAINER' 未运行"
        log_info "请先使用 './deploy.sh start' 启动服务"
        exit 1
    fi
    log_info "PostgreSQL容器状态检查通过"
}

# 等待PostgreSQL服务启动
wait_for_postgres() {
    local database=${1:-$DB_NAME}
    log_info "等待PostgreSQL服务启动..."
    
    local timeout=60
    local counter=0
    
    while ! docker exec "$DB_CONTAINER" pg_isready -U "$DB_USER" -d "$database" > /dev/null 2>&1; do
        if [ $counter -ge $timeout ]; then
            log_error "PostgreSQL启动超时"
            exit 1
        fi
        counter=$((counter + 1))
        sleep 1
    done
    
    log_success "PostgreSQL服务已就绪"
}

# 检查数据库是否存在
database_exists() {
    local database=$1
    docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='$database'" | grep -q 1
}

# 创建数据库
create_database() {
    local database=$1
    local description=$2
    
    log_info "创建数据库: $database"
    
    if database_exists "$database"; then
        log_warning "数据库 '$database' 已存在"
        return 0
    fi
    
    docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d postgres -c "CREATE DATABASE \"$database\";"
    log_success "$description 创建完成"
}

# 删除数据库
drop_database() {
    local database=$1
    local description=$2
    
    log_warning "即将删除数据库: $database"
    read -p "确定要删除 $description 吗? (输入 'yes' 确认): " confirm
    
    if [[ "$confirm" == "yes" ]]; then
        if database_exists "$database"; then
            # 终止所有连接到该数据库的会话
            docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d postgres -c "
                SELECT pg_terminate_backend(pid)
                FROM pg_stat_activity
                WHERE datname = '$database' AND pid <> pg_backend_pid();
            " > /dev/null 2>&1 || true
            
            # 删除数据库
            docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d postgres -c "DROP DATABASE \"$database\";"
            log_success "$description 删除完成"
        else
            log_warning "数据库 '$database' 不存在"
        fi
    else
        log_info "取消删除操作"
    fi
}

# 执行SQL文件
execute_sql_file() {
    local database=$1
    local sql_file=$2
    local file_name=$(basename "$sql_file")
    
    if [[ -f "$sql_file" ]]; then
        log_info "   执行: $file_name"
        docker exec -i "$DB_CONTAINER" psql -U "$DB_USER" -d "$database" < "$sql_file"
    else
        log_warning "   跳过: $file_name (文件不存在)"
    fi
}

# 初始化数据库结构
init_database_schema() {
    local database=$1
    local description=$2
    
    log_info "初始化 $description 表结构..."
    
    # 按顺序执行SQL文件
    local sql_files=(
        "${SQL_DIR}/01_schema.sql"
        "${SQL_DIR}/02_functions.sql"
        "${SQL_DIR}/03_seed_data.sql"
    )
    
    for sql_file in "${sql_files[@]}"; do
        execute_sql_file "$database" "$sql_file"
    done
    
    log_success "$description 初始化完成"
}

# 初始化生产数据库
init_production_db() {
    log_info "🗄️  初始化生产数据库..."
    
    check_postgres_container
    wait_for_postgres "postgres"
    
    create_database "$DB_NAME" "生产数据库"
    wait_for_postgres "$DB_NAME"
    init_database_schema "$DB_NAME" "生产数据库"
    
    log_success "生产数据库初始化完成!"
}

# 初始化测试数据库
init_test_db() {
    log_info "🧪 初始化测试数据库..."
    
    check_postgres_container
    wait_for_postgres "postgres"
    
    create_database "$DB_TEST_NAME" "测试数据库"
    wait_for_postgres "$DB_TEST_NAME"
    init_database_schema "$DB_TEST_NAME" "测试数据库"
    
    log_success "测试数据库初始化完成!"
}

# 重置生产数据库
reset_production_db() {
    log_info "🔄 重置生产数据库..."
    
    check_postgres_container
    drop_database "$DB_NAME" "生产数据库"
    init_production_db
}

# 重置测试数据库
reset_test_db() {
    log_info "🔄 重置测试数据库..."
    
    check_postgres_container
    drop_database "$DB_TEST_NAME" "测试数据库"
    init_test_db
}

# 导入数据
import_data() {
    local database=${1:-$DB_NAME}
    local sql_file=$2
    
    if [[ -z "$sql_file" ]]; then
        log_error "请指定要导入的SQL文件"
        log_info "用法: $0 import [数据库名] <SQL文件路径>"
        exit 1
    fi
    
    if [[ ! -f "$sql_file" ]]; then
        log_error "SQL文件不存在: $sql_file"
        exit 1
    fi
    
    log_info "导入数据到数据库: $database"
    check_postgres_container
    wait_for_postgres "$database"
    
    execute_sql_file "$database" "$sql_file"
    log_success "数据导入完成"
}

# 导出数据
export_data() {
    local database=${1:-$DB_NAME}
    local output_file=$2
    
    if [[ -z "$output_file" ]]; then
        # 使用默认文件名
        mkdir -p "$BACKUP_DIR"
        output_file="${BACKUP_DIR}/$(date +%Y%m%d_%H%M%S)_${database}.sql"
    fi
    
    log_info "导出数据库: $database"
    check_postgres_container
    wait_for_postgres "$database"
    
    # 确保输出目录存在
    mkdir -p "$(dirname "$output_file")"
    
    # 导出数据库
    docker exec "$DB_CONTAINER" pg_dump -U "$DB_USER" -d "$database" > "$output_file"
    log_success "数据导出完成: $output_file"
}

# 备份数据库
backup_databases() {
    log_info "📦 备份所有数据库..."
    
    check_postgres_container
    mkdir -p "$BACKUP_DIR"
    
    local timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_dir="${BACKUP_DIR}/backup_${timestamp}"
    mkdir -p "$backup_dir"
    
    # 备份生产数据库
    if database_exists "$DB_NAME"; then
        log_info "备份生产数据库..."
        docker exec "$DB_CONTAINER" pg_dump -U "$DB_USER" -d "$DB_NAME" > "${backup_dir}/${DB_NAME}.sql"
        log_success "生产数据库备份完成"
    fi
    
    # 备份测试数据库
    if database_exists "$DB_TEST_NAME"; then
        log_info "备份测试数据库..."
        docker exec "$DB_CONTAINER" pg_dump -U "$DB_USER" -d "$DB_TEST_NAME" > "${backup_dir}/${DB_TEST_NAME}.sql"
        log_success "测试数据库备份完成"
    fi
    
    log_success "数据库备份完成: $backup_dir"
}

# 显示数据库状态
show_status() {
    log_info "📊 数据库状态信息:"
    
    check_postgres_container
    
    echo ""
    echo "🐳 容器状态:"
    docker ps | grep "$DB_CONTAINER" || log_warning "PostgreSQL容器未运行"
    
    echo ""
    echo "🗄️  数据库列表:"
    docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d postgres -c "
        SELECT 
            datname as \"数据库名\",
            pg_size_pretty(pg_database_size(datname)) as \"大小\",
            datcollate as \"排序规则\"
        FROM pg_database 
        WHERE datname IN ('$DB_NAME', '$DB_TEST_NAME')
        ORDER BY datname;
    " 2>/dev/null || log_warning "无法获取数据库信息"
    
    echo ""
    echo "📋 表结构信息:"
    
    # 检查生产数据库
    if database_exists "$DB_NAME"; then
        echo "  生产数据库 ($DB_NAME):"
        docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d "$DB_NAME" -c "
            SELECT 
                schemaname as \"模式\",
                tablename as \"表名\",
                tableowner as \"所有者\"
            FROM pg_tables 
            WHERE schemaname = 'public'
            ORDER BY tablename;
        " 2>/dev/null || log_warning "无法获取生产数据库表信息"
    else
        echo "  生产数据库: 不存在"
    fi
    
    echo ""
    # 检查测试数据库
    if database_exists "$DB_TEST_NAME"; then
        echo "  测试数据库 ($DB_TEST_NAME):"
        docker exec "$DB_CONTAINER" psql -U "$DB_USER" -d "$DB_TEST_NAME" -c "
            SELECT 
                schemaname as \"模式\",
                tablename as \"表名\",
                tableowner as \"所有者\"
            FROM pg_tables 
            WHERE schemaname = 'public'
            ORDER BY tablename;
        " 2>/dev/null || log_warning "无法获取测试数据库表信息"
    else
        echo "  测试数据库: 不存在"
    fi
}

# 显示帮助信息
show_help() {
    echo "AI幻灯片助手系统 数据库管理脚本"
    echo ""
    echo "用法:"
    echo "  $0 [命令] [选项]"
    echo ""
    echo "初始化命令:"
    echo "  init              - 初始化生产数据库"
    echo "  init-test         - 初始化测试数据库"
    echo ""
    echo "清理命令:"
    echo "  drop              - 删除生产数据库（危险操作）"
    echo "  drop-test         - 删除测试数据库（危险操作）"
    echo ""
    echo "重置命令:"
    echo "  reset             - 重置生产数据库（删除后重新创建）"
    echo "  reset-test        - 重置测试数据库（删除后重新创建）"
    echo ""
    echo "数据管理命令:"
    echo "  import <文件>     - 导入SQL文件到生产数据库"
    echo "  import-test <文件> - 导入SQL文件到测试数据库"
    echo "  export [文件]     - 导出生产数据库"
    echo "  export-test [文件] - 导出测试数据库"
    echo "  backup            - 备份所有数据库"
    echo ""
    echo "查询命令:"
    echo "  status            - 显示数据库状态信息"
    echo "  help              - 显示此帮助信息"
    echo ""
    echo "数据库配置:"
    echo "  容器名: $DB_CONTAINER"
    echo "  用户名: $DB_USER"
    echo "  生产数据库: $DB_NAME"
    echo "  测试数据库: $DB_TEST_NAME"
    echo ""
    echo "示例:"
    echo "  $0 init                              # 初始化生产数据库"
    echo "  $0 init-test                         # 初始化测试数据库"
    echo "  $0 reset                             # 重置生产数据库"
    echo "  $0 import data.sql                   # 导入数据到生产数据库"
    echo "  $0 import-test test_data.sql         # 导入数据到测试数据库"
    echo "  $0 export /tmp/backup.sql            # 导出生产数据库"
    echo "  $0 backup                            # 备份所有数据库"
    echo "  $0 status                            # 查看数据库状态"
    echo ""
    echo "注意事项:"
    echo "  - 执行前确保PostgreSQL容器正在运行 (./deploy.sh start)"
    echo "  - 删除和重置操作会永久删除数据，请谨慎使用"
    echo "  - 备份文件默认保存在 workspace/backups/ 目录"
}

# 主函数
main() {
    case "${1:-help}" in
        init)
            init_production_db
            ;;
        init-test)
            init_test_db
            ;;
        drop)
            drop_database "$DB_NAME" "生产数据库"
            ;;
        drop-test)
            drop_database "$DB_TEST_NAME" "测试数据库"
            ;;
        reset)
            reset_production_db
            ;;
        reset-test)
            reset_test_db
            ;;
        import)
            import_data "$DB_NAME" "$2"
            ;;
        import-test)
            import_data "$DB_TEST_NAME" "$2"
            ;;
        export)
            export_data "$DB_NAME" "$2"
            ;;
        export-test)
            export_data "$DB_TEST_NAME" "$2"
            ;;
        backup)
            backup_databases
            ;;
        status)
            show_status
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