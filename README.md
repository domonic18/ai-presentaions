# AI幻灯片助手

基于AI的在线幻灯片编辑和生成系统，为教育工作者提供智能化的课件制作工具。

## 项目特点

- 🤖 **AI驱动**: 智能内容生成与布局优化
- 🎨 **多主题支持**: 5+专业主题模板
- 📝 **富文本编辑**: 基于Tiptap的现代编辑器
- 🔍 **智能图标**: 语义搜索匹配图标
- 📊 **实时协作**: 支持多人实时编辑
- 📱 **响应式设计**: 跨设备访问体验

## 技术架构

### 前端技术栈
- **框架**: Next.js 14 + React 18 + TypeScript
- **UI**: Tailwind CSS + Ant Design
- **状态管理**: Redux Toolkit
- **富文本编辑**: Tiptap
- **图表**: ECharts

### 后端技术栈
- **框架**: FastAPI + Python 3.10+
- **数据库**: PostgreSQL + Redis
- **AI**: OpenAI API + LangChain
- **向量数据库**: ChromaDB
- **异步处理**: Celery
- **实验跟踪**: MLflow

## 快速开始

### 环境要求
- Docker & Docker Compose
- Python 3.10+
- Node.js 18+
- VSCode (推荐)

### 开发环境设置

1. **克隆项目**
   ```bash
   git clone https://github.com/your-username/ai_ppt_assistant.git
   cd ai_ppt_assistant
   ```

2. **配置环境变量**
   ```bash
   # 复制环境变量文件
   cp config/development.env .env
   
   # 编辑配置文件，添加OpenAI API Key等
   vim .env
   ```

3. **启动开发环境**
   ```bash
   # 使用新的部署脚本一键启动（推荐）
   ./scripts/deploy.sh start
   
   # 或手动启动（传统方式）
   # 启动辅助服务
   docker-compose -f docker-compose-dev.yml up -d
   
   # 初始化数据库（首次运行）
   ./scripts/database.sh init
   ./scripts/database.sh init-test
   ```

4. **启动后端应用**
   - 在VSCode中打开项目
   - 按F5或使用菜单启动后端调试
   - 访问 http://localhost:8000/api/v1/docs 查看API文档

5. **安装后端依赖** (如果需要本地开发)
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

### 服务端口

| 服务 | 端口 | 容器名 | 说明 |
|------|------|--------|------|
| 后端API | 8000 | - | FastAPI应用（本地开发） |
| 前端应用 | 3000 | - | Next.js应用（本地开发） |
| PostgreSQL | 5432 | ai_ppt_postgres | 主数据库 |
| Redis | 6379 | ai_ppt_redis | 缓存和消息队列 |
| ChromaDB | 8001 | ai_ppt_chroma | 向量数据库 |
| MLflow | 5001 | ai_ppt_mlflow | 实验跟踪 |

## 项目结构

```
ai_ppt_assistant/
├── frontend/          # Next.js前端应用
├── backend/           # FastAPI后端应用
│   ├── app/
│   │   ├── api/       # API路由
│   │   ├── core/      # 核心配置
│   │   ├── db/        # 数据库
│   │   ├── models/    # 数据模型
│   │   ├── schemas/   # Pydantic模型
│   │   ├── services/  # 业务逻辑
│   │   └── utils/     # 工具函数
│   └── tests/         # 测试代码
├── config/            # 环境配置
├── docker/            # Docker配置
├── scripts/           # 运维脚本
├── assets/            # 静态资源
├── init_data/         # 数据库初始化
├── docs/              # 项目文档
└── workspace/         # 数据持久化
```

## 开发指南

### API开发
- 遵循RESTful设计原则
- 使用Pydantic进行数据验证
- 实现完整的错误处理
- 添加适当的文档注释

### 脚本工具

#### 部署脚本 (deploy.sh)
```bash
# 启动所有服务
./scripts/deploy.sh start

# 停止所有服务
./scripts/deploy.sh stop

# 重启所有服务
./scripts/deploy.sh restart

# 构建Docker镜像
./scripts/deploy.sh build

# 查看服务状态
./scripts/deploy.sh status

# 查看服务日志
./scripts/deploy.sh logs [服务名]

# 健康检查
./scripts/deploy.sh health

# 清理所有数据（危险操作）
./scripts/deploy.sh clean

# 查看帮助
./scripts/deploy.sh help
```

#### 数据库脚本 (database.sh)
```bash
# 初始化生产数据库
./scripts/database.sh init

# 初始化测试数据库
./scripts/database.sh init-test

# 重置数据库（删除后重新创建）
./scripts/database.sh reset
./scripts/database.sh reset-test

# 删除数据库（危险操作）
./scripts/database.sh drop
./scripts/database.sh drop-test

# 导入/导出数据
./scripts/database.sh import data.sql
./scripts/database.sh export backup.sql
./scripts/database.sh import-test test_data.sql

# 备份所有数据库
./scripts/database.sh backup

# 查看数据库状态
./scripts/database.sh status

# 查看帮助
./scripts/database.sh help
```

### 数据库迁移
```bash
cd backend
alembic revision --autogenerate -m "描述变更"
alembic upgrade head
```

### 测试
```bash
# 后端测试
cd backend
pytest tests/ -v

# 代码格式化
black app/
isort app/

# 类型检查
mypy app/
```

## 部署

### Docker部署

#### 使用部署脚本（推荐）
```bash
# 一键启动所有服务
./scripts/deploy.sh start

# 查看服务状态
./scripts/deploy.sh status

# 查看日志
./scripts/deploy.sh logs backend
```

#### 手动Docker部署
```bash
# 构建并启动所有服务
docker-compose -f docker-compose-dev.yml up -d

# 查看服务状态
docker-compose -f docker-compose-dev.yml ps

# 查看日志
docker-compose -f docker-compose-dev.yml logs -f
```

## 常见问题

### 数据持久化问题
如果PostgreSQL数据没有正确持久化到workspace目录：

1. **检查权限**：
   ```bash
   ls -la workspace/
   ./scripts/fix-workspace-permissions.sh
   ```

2. **重新创建容器**：
   ```bash
   # 使用部署脚本
   ./scripts/deploy.sh stop
   ./scripts/deploy.sh start
   
   # 或手动操作
   docker-compose -f docker-compose-dev.yml down -v
   docker-compose -f docker-compose-dev.yml up -d
   ```

3. **手动设置权限**：
   ```bash
   sudo chown -R 999:999 workspace/db_data
   sudo chown -R 999:999 workspace/redis_data
   ```

### 容器启动失败
1. **检查端口占用**：
   ```bash
   lsof -i :5432  # PostgreSQL
   lsof -i :6379  # Redis
   ```

2. **查看容器日志**：
   ```bash
   docker logs ai_ppt_postgres
   docker logs ai_ppt_redis
   ```

3. **重启服务**：
   ```bash
   docker-compose -f docker-compose-dev.yml restart
   ```

### 数据库连接问题
1. **等待服务完全启动**：
   ```bash
   # 检查数据库是否就绪
   docker exec ai_ppt_postgres pg_isready -U ai_ppt_user -d ai_ppt_db
   ```

2. **重新初始化数据库**：
   ```bash
   # 使用数据库脚本重新初始化
   ./scripts/database.sh reset
   ./scripts/database.sh reset-test
   ```

### 生产环境配置
1. 复制生产环境配置：`cp config/production.env .env`
2. 修改配置文件中的敏感信息
3. 使用HTTPS和安全的密钥
4. 配置备份和监控

## 文档

- [API文档](docs/api/) - 接口设计规范
- [架构设计](docs/arch/) - 系统架构说明
- [需求文档](docs/prd/) - 产品需求
- [开发计划](docs/plan/) - 项目开发计划

## 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

- 项目链接: [https://github.com/your-username/ai_ppt_assistant](https://github.com/your-username/ai_ppt_assistant)
- 问题反馈: [Issues](https://github.com/your-username/ai_ppt_assistant/issues)

---

> 本项目正在积极开发中，欢迎提出建议和贡献代码！ 