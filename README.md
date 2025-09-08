# AI幻灯片助手

基于AI的在线幻灯片编辑和生成系统，为教育工作者提供智能化的课件制作工具。

## 功能演示

![功能演示](docs/assets/demo.gif)

> 注：请将实际的功能演示GIF文件放置在assets目录下

## 项目特点

- 🤖 **AI驱动**: 智能内容生成与布局优化
- 🎨 **多主题支持**: 可自定义主题模板，支持中英文切换
- 📝 **富文本编辑**: 基于Plate的现代编辑器，支持AI辅助写作
- 🖼️ **AI图片生成**: 通过提示词生成相关图片
- 🔍 **智能图标**: 语义搜索匹配图标
- 📊 **数据可视化**: 支持图表和数据展示
- 📱 **响应式设计**: 跨设备访问体验
- 📤 **导出功能**: 支持PPTX格式导出

## 技术架构

### 前端技术栈
- **框架**: Next.js 14 + React 18 + TypeScript
- **UI**: Tailwind CSS + Shadcn UI
- **状态管理**: Zustand
- **富文本编辑**: Plate
- **国际化**: next-intl
- **数据请求**: TanStack Query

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

### 使用Docker快速部署

1. **克隆项目**
   ```bash
   git clone https://git.code.tencent.com/bjss/aigc/ai_presentation.git
   cd ai_presentation
   ```

2. **配置环境变量**
   ```bash
   # 统一在 config 目录维护环境变量
   cp config/.env.example config/.env
   
   # 编辑配置文件，添加 API Key 等（如 OPENAI_API_KEY）
   vim config/.env
   
   # 配置腾讯云Cos
   COS_SECRET_ID=your-cos-secret-id-here
   COS_SECRET_KEY=your-cos-secret-key-here
   COS_REGION=ap-beijing
   COS_BUCKET=your-bucket-name-here
   
   # 配置API地址 (Docker部署默认使用backend容器)
   NEXT_PUBLIC_API_URL=http://backend:8080/api/v1
   
   # 本地开发时取消注释下面这行，注释上面那行
   # NEXT_PUBLIC_API_URL=http://localhost:8080/api/v1
   
   ```
3. **启动服务**
   ```bash
   # 使用部署脚本一键启动
   ./scripts/deploy.sh start
   ```

4. **访问应用**
   - 前端: http://localhost

### API地址配置说明

项目支持两种部署场景的API地址配置：

#### 1. Docker部署场景 (默认)
- 使用Nginx反向代理，前端通过相对路径访问API
- 默认配置: 无需配置 `NEXT_PUBLIC_API_URL`，系统自动使用 `/api/v1`
- 工作原理: 前端请求 `/api/v1/xxx` → Nginx代理到 `http://backend:8080/api/v1/xxx`
- 优势: 符合反向代理最佳实践，避免跨容器直接访问

#### 2. 本地开发场景
- 前端直接连接本地后端服务
- 配置示例: 创建 `config/.env.local` 并设置 `NEXT_PUBLIC_API_URL=http://localhost:8080/api/v1`
- 后端服务主机: `localhost`
- 后端服务端口: `8080`

#### 配置切换指南
```bash
# Docker部署 - 无需配置，使用默认相对路径 /api/v1
# 无需设置 NEXT_PUBLIC_API_URL

# 本地开发 - 创建配置文件并设置完整URL
cp config/.env.local.example config/.env.local
# 编辑 config/.env.local 设置:
# NEXT_PUBLIC_API_URL=http://localhost:8080/api/v1
```

#### 本地开发快速设置
```bash
# 复制本地开发配置模板并设置API地址
cp config/.env.local.example config/.env.local
# 编辑 config/.env.local 取消注释并设置:
# NEXT_PUBLIC_API_URL=http://localhost:8080/api/v1

# 启动本地开发服务
npm run dev  # 前端
python main.py  # 后端
```

### 开发环境设置

#### 后端开发

1. **启动辅助服务**
   ```bash
   # 编辑config/.env.develop文件，添加API Key等
   vim config/.env.develop

   # 启动数据库、Redis等服务
   docker-compose -f docker-compose-dev.yml up -d
   
   ```

2. **安装后端依赖**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **运行后端服务**
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8080
   ```

#### 前端开发

1. **安装前端依赖**
   ```bash
   cd frontend
   npm install
   ```

2. **运行前端服务**
   ```bash
   cd frontend
   npm run dev
   ```

3. **访问开发服务器**
   - 前端: http://localhost:3005

### 服务端口

| 服务 | 端口 | 容器名 | 说明 |
|------|------|--------|------|
| 后端API | 8080 | - | FastAPI应用（本地开发） |
| 前端应用 | 3005 | - | Next.js应用（本地开发） |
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

## 文档

- [API文档](docs/api/) - 接口设计规范
- [架构设计](docs/arch/) - 系统架构说明
- [需求文档](docs/prd/) - 产品需求
- [开发计划](docs/plan/) - 项目开发计划
- [脚本工具](scripts/README.md) - 部署和维护脚本说明
- [测试文档](backend/tests/README.md) - 测试用例和方法

---

## 主要问题
- **PPT编辑功能**：基于plate的PPT编辑器，只是完成了雏形，对于更细粒度的排版、富媒体的编辑、图表的编辑、动画的编辑、交互的编辑等，还需要进一步的开发。
- **PPT导出功能**：在线PPT导出为PPTX文件，只是完成了基本功能流程，导出的内容与在线PPT还是有非常大的差别，这需要不断地细节打磨。
- **PPT生成功能**：
  - 目前只是实现基础的大纲生成，不支持更加复杂的生成需求(例如：Gamma的完整模式、压缩模式等)；
  - PPT还没有加入Agent+MCP的能力，因此在生成PPT内容时，还无法使用RAG、Web搜索等工具。

## 后台管理与默认管理员

- 默认管理员账号在后端启动时自动创建（若不存在）：
  - 邮箱：`user@ai-ppt.com`
  - 密码：`admin123`
  - 角色：`ADMIN`
  - 超级权限：`is_superuser = true`
- 登录后可访问后台页面：`/admin`，在侧边栏进入“模型配置”进行模型的增删改查与密钥维护。
- 如需修改默认管理员密码，请登录后在“用户资料”中更新，或在数据库中直接更新 `users` 表。

## 常见问题与解决方案

### 模型配置失败：加密密钥未配置

**错误信息**: `AttributeError: 'NoneType' object has no attribute 'encode'`

**原因**: 未配置 `MODELS_ENCRYPTION_KEY` 环境变量，导致无法加密存储AI模型的API密钥。

**解决方案**:
1. 生成加密密钥：
   ```bash
   python -c "from cryptography.fernet import Fernet; print('MODELS_ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
   ```
2. 将生成的密钥添加到 `config/.env` 文件中
3. 重启后端服务

### 模型API密钥加密

系统使用 Fernet 对称加密来安全存储AI模型的API密钥。配置的 `MODELS_ENCRYPTION_KEY` 必须满足：
- 长度：32字节的base64编码字符串
- 格式：URL安全的base64编码
- 安全性：生产环境应使用不同的密钥

> 本项目正在积极开发中，欢迎提出建议和贡献代码！ 