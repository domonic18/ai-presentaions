# Scripts 目录说明

本目录包含AI幻灯片助手系统的运维和管理脚本。

## 脚本概览

### 📦 deploy.sh - 部署管理脚本
**主要功能**: Docker容器编排、服务生命周期管理
- 一键启动/停止/重启所有服务
- 构建Docker镜像
- 查看服务状态和日志
- 系统健康检查
- 数据清理

### 🗄️ database.sh - 数据库管理脚本  
**主要功能**: 数据库生命周期管理
- 初始化生产/测试数据库
- 数据库重置和清理
- 数据导入/导出
- 数据备份和恢复
- 数据库状态查询



## 快速开始

### 首次运行
```bash
# 1. 启动所有服务（自动创建目录和环境配置）
./scripts/deploy.sh start

# 2. 初始化数据库
./scripts/database.sh init      # 生产数据库
./scripts/database.sh init-test # 测试数据库

# 3. 检查系统状态
./scripts/deploy.sh status
./scripts/database.sh status
```

### 日常开发
```bash
# 启动开发环境
./scripts/deploy.sh start

# 查看日志
./scripts/deploy.sh logs
./scripts/deploy.sh logs postgres  # 查看特定服务日志

# 重启服务
./scripts/deploy.sh restart

# 停止服务
./scripts/deploy.sh stop
```

### 数据库操作
```bash
# 重置测试数据库
./scripts/database.sh reset-test

# 备份数据
./scripts/database.sh backup

# 导出数据
./scripts/database.sh export backup.sql

# 导入测试数据
./scripts/database.sh import-test test_data.sql
```

### 故障排除
```bash
# 健康检查
./scripts/deploy.sh health

# 查看容器状态
./scripts/deploy.sh status

# 检查数据库状态
./scripts/database.sh status

# 权限问题已自动处理（deploy.sh会自动修复权限）

# 完全重置环境（危险操作）
./scripts/deploy.sh clean
```

## 脚本详细说明

### deploy.sh 命令详解

| 命令 | 功能 | 说明 |
|------|------|------|
| `start` | 启动所有服务 | 自动创建目录、检查环境、启动容器 |
| `stop` | 停止所有服务 | 优雅停止所有Docker容器 |
| `restart` | 重启所有服务 | 停止后重新启动 |
| `build` | 构建镜像 | 重新构建Docker镜像 |
| `logs [服务名]` | 查看日志 | 实时查看服务日志，可指定特定服务 |
| `status` | 服务状态 | 显示所有容器的运行状态 |
| `health` | 健康检查 | 检查各服务的健康状态 |
| `clean` | 清理数据 | **危险操作**：删除所有容器和数据 |

### database.sh 命令详解

| 命令 | 功能 | 说明 |
|------|------|------|
| `init` | 初始化生产库 | 创建生产数据库并执行初始化脚本 |
| `init-test` | 初始化测试库 | 创建测试数据库并执行初始化脚本 |
| `reset` | 重置生产库 | **危险操作**：删除并重新创建生产数据库 |
| `reset-test` | 重置测试库 | **危险操作**：删除并重新创建测试数据库 |
| `drop` | 删除生产库 | **危险操作**：删除生产数据库 |
| `drop-test` | 删除测试库 | **危险操作**：删除测试数据库 |
| `import <文件>` | 导入到生产库 | 将SQL文件导入生产数据库 |
| `import-test <文件>` | 导入到测试库 | 将SQL文件导入测试数据库 |
| `export [文件]` | 导出生产库 | 导出生产数据库到SQL文件 |
| `export-test [文件]` | 导出测试库 | 导出测试数据库到SQL文件 |
| `backup` | 备份所有库 | 备份生产和测试数据库 |
| `status` | 数据库状态 | 显示数据库和表的详细信息 |

## 环境要求

- Docker (>= 20.10)
- Docker Compose (>= 2.0)
- Bash shell
- curl (用于健康检查)

## 文件结构

```
scripts/
├── deploy.sh    # 部署管理脚本
├── database.sh  # 数据库管理脚本
└── README.md    # 本说明文档
```

## 数据持久化

所有数据都持久化在 `workspace/` 目录下：

```
workspace/
├── db_data/       # PostgreSQL数据
├── redis_data/    # Redis数据
├── chroma_data/   # ChromaDB数据
├── mlflow_data/   # MLflow数据
├── log/           # 系统日志
├── uploads/       # 用户上传文件
└── backups/       # 数据库备份（由database.sh创建）
```

## 安全注意事项

⚠️ **危险操作**：以下命令会永久删除数据，使用时请务必小心：
- `./scripts/deploy.sh clean`
- `./scripts/database.sh drop`
- `./scripts/database.sh drop-test`
- `./scripts/database.sh reset`
- `./scripts/database.sh reset-test`

建议在执行危险操作前：
1. 备份重要数据：`./scripts/database.sh backup`
2. 确认操作对象：`./scripts/database.sh status`
3. 在测试环境中先验证操作

## 故障排除

### 权限问题
```bash
# 权限问题通常由deploy.sh自动处理
# 如果仍有问题，可手动修复
sudo chown -R 999:999 workspace/db_data
sudo chown -R 999:999 workspace/redis_data
```

### 端口冲突
```bash
# 检查端口占用
lsof -i :5432  # PostgreSQL
lsof -i :6379  # Redis
lsof -i :8001  # ChromaDB
lsof -i :5001  # MLflow

# 如有冲突，停止占用进程或修改docker-compose-dev.yml中的端口配置
```

### 容器启动失败
```bash
# 查看详细日志
./scripts/deploy.sh logs [容器名]

# 重新构建镜像
./scripts/deploy.sh build

# 完全重置（删除所有数据）
./scripts/deploy.sh clean
./scripts/deploy.sh start
```

## 更新日志

- **v2.0** (当前版本)
  - 新增 `deploy.sh` 综合部署脚本
  - 新增 `database.sh` 专业数据库管理脚本
  - 支持完整的生命周期管理
  - 添加健康检查和状态监控
  - 完善的错误处理和用户提示

- **v1.0** (已废弃)
  - 旧版本包含多个独立脚本，已整合到v2.0版本中

---

💡 **提示**: 建议使用新版本的 `deploy.sh` 和 `database.sh` 脚本，它们提供了更完善的功能和更好的用户体验。 