# AI幻灯片助手架构设计文档

## 1. 系统概述

AI幻灯片助手是一个基于AI的在线幻灯片编辑和生成系统，采用B/S架构，为教育工作者提供智能化的课件制作工具。系统通过AI技术实现内容自动生成、智能排版和图片生成，大幅提升课件制作效率。

### 1.1 系统目标

- 为教育工作者提供简单易用的幻灯片制作工具
- 通过AI技术自动生成高质量幻灯片内容
- 支持多种布局和主题风格
- 提供便捷的编辑、分享和导出功能

### 1.2 技术栈概览

#### 前端技术栈

- **框架**: React 18 + Next.js 14
- **UI组件库**: Ant Design + Tailwind CSS
- **状态管理**: Redux Toolkit
- **富文本编辑**: Slate.js
- **图表库**: ECharts
- **拖拽功能**: react-dnd
- **类型检查**: TypeScript
- **动画效果**: Framer Motion

#### 后端技术栈

- **框架**: FastAPI (Python 3.10+)
- **数据库**: PostgreSQL
- **ORM**: SQLAlchemy + Alembic
- **AI框架**: LangChain
- **LLM集成**: OpenAI API (支持多模型配置)
- **文档处理**: python-pptx, python-docx
- **图像生成**: DALL-E API
- **异步处理**: Celery + Redis
- **身份认证**: JWT + OAuth2
- **AI实验跟踪**: MLflow

## 2. 工程目录结构

为了更好地组织和管理项目，整个工程采用单一代码库(Monorepo)的结构，规划如下：

```
/
├── frontend/                     # 前端应用 (Next.js)
│   └── package.json              # 前端依赖配置
├── backend/                      # 后端应用 (FastAPI)
│   ├── requirements.txt          # 后端依赖配置
│   └── alembic/                  # 数据库迁移
├── config/                       # 配置文件目录
│   ├── .env.example              # 环境变量示例文件
│   ├── development.env           # 开发环境配置
│   ├── production.env            # 生产环境配置
│   └── test.env                  # 测试环境配置
├── docker/                       # Docker相关文件
│   ├── frontend/                 # 前端服务Docker配置
│   │   └── Dockerfile            # 前端Dockerfile
│   ├── backend/                  # 后端服务Docker配置
│   │   └── Dockerfile            # 后端Dockerfile
│   ├── worker/                   # Worker服务Docker配置
│   │   └── Dockerfile            # Worker Dockerfile
│   └── nginx/                    # Nginx服务Docker配置
│       ├── Dockerfile            # Nginx Dockerfile
│       └── nginx.conf            # Nginx配置文件
├── scripts/                      # 运维和工具脚本
│   ├── setup.sh                  # 项目初始化脚本
│   ├── deploy.sh                 # 部署脚本
│   ├── backup.sh                 # 数据备份脚本
│   └── seed_data.py              # 测试数据生成脚本
├── init_data/                    # 初始化数据
│   ├── migrations/               # 数据库迁移脚本
│   │   ├── versions/             # 迁移版本
│   │   └── env.py                # 迁移环境配置
│   ├── sql/                      # SQL初始化脚本
│   │   ├── 01_schema.sql         # 数据库结构初始化
│   │   ├── 02_functions.sql      # 数据库函数初始化
│   │   └── 03_seed_data.sql      # 基础数据初始化
│   └── themes/                   # 预设主题数据
│       └── default_themes.json   # 默认主题配置
├── docs/                         # 项目文档
│   ├── api/                      # API接口文档
│   ├── arch/                     # 架构设计文档
│   ├── design/                   # 交互设计原型
│   ├── prd/                      # 产品需求文档
│   └── references/               # 参考资料
├── workspace/                    # 工作区 (非代码文件)
│   ├── db_data/                  # 数据库持久化文件
│   ├── log/                      # 系统日志文件
│   │   ├── backend.log
│   │   └── frontend.log
│   ├── mlflow_data/              # MLflow实验数据
│   └── uploads/                  # 用户上传文件
├── .gitignore                    # Git忽略文件配置
├── .env                          # 当前环境变量文件
├── docker-compose.yml            # Docker编排文件
└── README.md                     # 项目说明文档
```

## 3. 系统架构设计

### 3.1 整体架构图

```mermaid
graph TB
    subgraph "客户端层"
        A[Web浏览器] --> B[Next.js前端应用]
    end
    
    subgraph "前端应用层"
        B --> C[页面组件]
        B --> D[状态管理]
        B --> E[API客户端]
    end
    
    subgraph "API网关层"
        E --> F[FastAPI应用]
    end
    
    subgraph "业务逻辑层"
        F --> G[用户服务]
        F --> H[幻灯片生成服务]
        F --> I[文件服务]
        F --> J[分享服务]
    end
    
    subgraph "AI处理层"
        H --> K[内容生成]
        H --> L[图像生成]
        H --> M[布局优化]
    end
    
    subgraph "数据持久层"
        G --> N[PostgreSQL]
        H --> N
        I --> O[文件存储]
        J --> N
    end
```

### 3.2 系统组件说明

1. **客户端层**: 用户通过Web浏览器访问系统
2. **前端应用层**: 基于Next.js的单页应用，负责UI渲染和用户交互
3. **API网关层**: 提供RESTful API接口，处理前端请求
4. **业务逻辑层**: 实现核心业务功能，包括用户管理、幻灯片生成、文件处理等
5. **AI处理层**: 集成AI模型，实现内容生成、图像生成和布局优化
6. **数据持久层**: 负责数据存储和访问，包括关系型数据库和文件存储

### 3.3 部署架构

系统采用Docker容器化部署，主要包括以下容器：

1. **前端容器**: 运行Next.js应用
2. **后端API容器**: 运行FastAPI应用
3. **数据库容器**: 运行PostgreSQL数据库
4. **Redis容器**: 提供缓存和消息队列服务
5. **Celery Worker容器**: 处理异步任务
6. **Nginx容器**: 提供反向代理和静态资源服务

## 4. 前端架构设计

### 4.1 目录结构

```
frontend/
├── app/                          # Next.js App Router
│   ├── (auth)/                   # 认证相关页面
│   │   ├── login/                # 登录页面
│   │   ├── register/             # 注册页面
│   │   └── reset-password/       # 重置密码页面
│   ├── dashboard/                # 仪表板页面
│   ├── editor/                   # 编辑器页面
│   │   ├── [id]/                 # 编辑特定幻灯片
│   │   └── components/           # 编辑器组件
│   ├── create/                   # 创建幻灯片页面
│   │   ├── step1/                # 内容输入步骤
│   │   ├── step2/                # 大纲确认步骤
│   │   ├── step3/                # 主题选择步骤
│   │   └── step4/                # 生成确认步骤
│   ├── share/                    # 分享页面
│   │   └── [id]/                 # 分享特定幻灯片
│   ├── play/                     # 播放页面
│   │   └── [id]/                 # 播放特定幻灯片
│   └── layout.tsx                # 全局布局
├── components/                    # 共享组件
│   ├── ui/                       # UI基础组件
│   ├── layouts/                  # 布局组件
│   ├── slides/                   # 幻灯片组件
│   │   ├── layouts/              # 幻灯片布局组件
│   │   ├── elements/             # 幻灯片元素组件
│   │   └── thumbnails/           # 缩略图组件
│   └── editor/                   # 编辑器组件
├── hooks/                        # 自定义Hooks
├── lib/                          # 工具库
│   ├── api/                      # API客户端
│   ├── utils/                    # 工具函数
│   └── constants/                # 常量定义
├── store/                        # Redux状态管理
│   ├── slices/                   # Redux切片
│   │   ├── authSlice.ts          # 认证状态
│   │   ├── editorSlice.ts        # 编辑器状态
│   │   ├── presentationSlice.ts  # 幻灯片状态
│   │   └── themeSlice.ts         # 主题状态
│   └── store.ts                  # Redux存储配置
└── types/                        # TypeScript类型定义
```

### 4.2 核心组件设计

#### 4.2.1 幻灯片编辑器组件

编辑器采用分层架构设计，主要包括以下组件：

1. **EditorCanvas**: 核心画布组件，负责渲染幻灯片内容
2. **SlideLayouts**: 不同布局的幻灯片模板组件
3. **ElementEditor**: 元素编辑器，包括文本、图片、图表等
4. **ThemeControls**: 主题控制组件，用于切换和自定义主题
5. **SlidesNavigation**: 幻灯片导航组件，用于切换和管理幻灯片

#### 4.2.2 幻灯片布局组件

系统支持6种基本布局，每种布局对应一个组件：

1. **MultiListLayout**: 多项列表布局
2. **ImageGridLayout**: 图片网格布局
3. **TextListLayout**: 文本+项目列表布局
4. **IconListLayout**: 图标列表布局
5. **ChartLayout**: 图表布局
6. **ChartListLayout**: 图表+列表布局

#### 4.2.3 富文本编辑器选型

本项目选用 **Slate.js** 作为富文本编辑器的基础框架，主要基于以下考量：

- **高度可定制性**: Slate.js 提供了非常底层的API，其数据结构（基于嵌套的Block和Inline节点）完全可控。这对于将幻灯片的每一个元素（标题、文本块、图片等）作为独立节点进行精确控制和AI操作至关重要。
- **数据驱动模型**: Slate.js 的核心思想是将文档视为一个JSON对象，所有操作都是对这个数据结构的转换，这与React的声明式思想高度契合，便于状态管理和功能开发。
- **强大的插件系统**: 虽然上手有一定门槛，但其灵活的插件系统为未来实现复杂的编辑交互（如实时协作、自定义元素渲染）提供了坚实的基础。

相比之下，Tiptap 虽然上手更快、开箱即用功能更多，但其更高层次的抽象可能在实现幻灯片这种非线性、结构化文档的复杂编辑逻辑时带来限制。因此，Slate.js 更符合本项目的长期发展需求。

#### 4.2.4 流式数据处理与打字机效果

前端采用React Hooks和EventSource API实现流式数据的实时处理和打字机效果展示。

**核心Hook实现**：

1. **流式生成Hook** (`frontend/hooks/useStreamGeneration.ts`)：
   ```typescript
   interface StreamGenerationState {
     status: string;
     chunks: ChunkData[];
     isGenerating: boolean;
     error: string | null;
     progress: number;
   }
   
   interface ChunkData {
     content: string;
     slideIndex?: number;
     elementType?: 'outline' | 'title' | 'content' | 'image';
     timestamp: number;
   }
   
   export const useStreamGeneration = (
     presentationId: string,
     sessionToken: string
   ) => {
     const [state, setState] = useState<StreamGenerationState>({
       status: '',
       chunks: [],
       isGenerating: false,
       error: null,
       progress: 0
     });
   
     const startGeneration = useCallback(async () => {
       setState(prev => ({ ...prev, isGenerating: true, error: null }));
       
       const eventSource = new EventSource(
         `/api/v1/presentations/generate/stream?presentation_id=${presentationId}&session_token=${sessionToken}`
       );
   
       eventSource.onmessage = (event) => {
         const data = JSON.parse(event.data);
         
         switch (data.type) {
           case 'status':
             setState(prev => ({ ...prev, status: data.status }));
             break;
           case 'chunk':
             setState(prev => ({
               ...prev,
               chunks: [...prev.chunks, {
                 content: data.chunk,
                 slideIndex: data.slide_index,
                 elementType: data.element_type,
                 timestamp: Date.now()
               }]
             }));
             break;
           case 'complete':
             setState(prev => ({ 
               ...prev, 
               isGenerating: false,
               progress: 100
             }));
             eventSource.close();
             break;
         }
       };
   
       eventSource.onerror = (error) => {
         setState(prev => ({ 
           ...prev, 
           error: '生成过程中发生错误',
           isGenerating: false 
         }));
         eventSource.close();
       };
     }, [presentationId, sessionToken]);
   
     return { ...state, startGeneration };
   };
   ```

2. **打字机效果Hook** (`frontend/hooks/useTypewriter.ts`)：
   ```typescript
   interface TypewriterOptions {
     speed?: number;
     enabled?: boolean;
     onComplete?: () => void;
   }
   
   export const useTypewriter = (
     text: string, 
     options: TypewriterOptions = {}
   ) => {
     const { speed = 50, enabled = true, onComplete } = options;
     const [displayText, setDisplayText] = useState('');
     const [isComplete, setIsComplete] = useState(false);
     const [currentIndex, setCurrentIndex] = useState(0);
   
     useEffect(() => {
       if (!enabled) {
         setDisplayText(text);
         setIsComplete(true);
         return;
       }
   
       setDisplayText('');
       setCurrentIndex(0);
       setIsComplete(false);
     }, [text, enabled]);
   
     useEffect(() => {
       if (!enabled || currentIndex >= text.length) {
         if (currentIndex >= text.length && !isComplete) {
           setIsComplete(true);
           onComplete?.();
         }
         return;
       }
   
       const timeout = setTimeout(() => {
         setDisplayText(prev => prev + text.charAt(currentIndex));
         setCurrentIndex(prev => prev + 1);
       }, speed);
   
       return () => clearTimeout(timeout);
     }, [currentIndex, text, speed, enabled, isComplete, onComplete]);
   
     return { displayText, isComplete };
   };
   ```

**组件集成示例**：

3. **幻灯片生成组件** (`frontend/components/create/GenerationProgress.tsx`)：
   ```typescript
   export const GenerationProgress: React.FC<{
     presentationId: string;
     sessionToken: string;
   }> = ({ presentationId, sessionToken }) => {
     const { status, chunks, isGenerating, startGeneration } = useStreamGeneration(
       presentationId, 
       sessionToken
     );
   
     const [currentSlides, setCurrentSlides] = useState<SlideData[]>([]);
   
     // 处理流式数据，构建幻灯片结构
     useEffect(() => {
       const slideMap = new Map<number, SlideData>();
       
       chunks.forEach(chunk => {
         if (chunk.elementType === 'outline') {
           // 处理大纲数据
         } else if (chunk.elementType === 'content' && chunk.slideIndex !== undefined) {
           const slide = slideMap.get(chunk.slideIndex) || { 
             index: chunk.slideIndex, 
             content: '' 
           };
           slide.content += chunk.content;
           slideMap.set(chunk.slideIndex, slide);
         }
       });
   
       setCurrentSlides(Array.from(slideMap.values()));
     }, [chunks]);
   
     return (
       <div className="generation-progress">
         <div className="status-bar">
           <span>{status}</span>
           {isGenerating && <LoadingSpinner />}
         </div>
         
         <div className="slides-preview">
           {currentSlides.map(slide => (
             <SlidePreview
               key={slide.index}
               slide={slide}
               typewriterEnabled={isGenerating}
             />
           ))}
         </div>
       </div>
     );
   };
   ```

4. **幻灯片预览组件** (`frontend/components/slides/SlidePreview.tsx`)：
   ```typescript
   export const SlidePreview: React.FC<{
     slide: SlideData;
     typewriterEnabled: boolean;
   }> = ({ slide, typewriterEnabled }) => {
     const { displayText: titleText } = useTypewriter(
       slide.title || '', 
       { enabled: typewriterEnabled, speed: 30 }
     );
     
     const { displayText: contentText } = useTypewriter(
       slide.content || '', 
       { enabled: typewriterEnabled, speed: 20 }
     );
   
     return (
       <div className="slide-preview">
         <h3 className="slide-title">
           {titleText}
           {typewriterEnabled && titleText.length < (slide.title?.length || 0) && (
             <span className="cursor">|</span>
           )}
         </h3>
         
         <div className="slide-content">
           {contentText}
           {typewriterEnabled && contentText.length < (slide.content?.length || 0) && (
             <span className="cursor">|</span>
           )}
         </div>
         
         {slide.images?.map((image, index) => (
           <img 
             key={index}
             src={image.url}
             alt={image.caption}
             className="slide-image fade-in"
           />
         ))}
       </div>
     );
   };
   ```

## 5. 后端架构设计

### 5.1 目录结构

```
backend/
├── app/                          # FastAPI应用
│   ├── api/                      # API路由
│   │   ├── v1/                   # API v1版本
│   │   │   ├── endpoints/        # API端点
│   │   │   │   ├── auth.py       # 认证相关API
│   │   │   │   ├── presentations.py # 幻灯片相关API
│   │   │   │   ├── users.py      # 用户相关API
│   │   │   │   └── files.py      # 文件相关API
│   │   │   └── router.py         # API路由配置
│   │   └── deps.py               # API依赖项
│   ├── core/                     # 核心模块
│   │   ├── config.py             # 配置管理 (新增AI模型配置)
│   │   ├── security.py           # 安全相关
│   │   └── events.py             # 事件处理
│   ├── db/                       # 数据库模块
│   │   ├── base.py               # 数据库基础配置
│   │   └── session.py            # 数据库会话
│   ├── models/                   # 数据库模型
│   │   ├── user.py               # 用户模型
│   │   ├── presentation.py       # 幻灯片模型
│   │   └── slide.py              # 单页幻灯片模型
│   ├── schemas/                  # Pydantic模式
│   │   ├── user.py               # 用户相关模式
│   │   ├── presentation.py       # 幻灯片相关模式
│   │   └── slide.py              # 单页幻灯片相关模式
│   ├── services/                 # 服务层
│   │   ├── auth.py               # 认证服务
│   │   ├── presentation.py       # 幻灯片服务
│   │   └── file.py               # 文件服务
│   ├── ai/                       # AI模块
│   │   ├── content_generator.py  # 内容生成器
│   │   ├── image_generator.py    # 图像生成器
│   │   └── layout_optimizer.py   # 布局优化器
│   ├── prompts/                  # Prompt模板 (新增)
│   │   ├── content/              # 内容生成模板
│   │   │   ├── summarize.jinja2
│   │   │   └── generate_slide.jinja2
│   │   └── image/                # 图像生成模板
│   │       └── create_style.jinja2
│   └── main.py                   # 应用入口
├── alembic/                      # 数据库迁移
├── tests/                        # 测试模块
└── worker/                       # Celery Worker
    ├── tasks/                    # 异步任务定义
    └── celery_app.py             # Celery应用配置
```

### 5.2 API设计原则

系统API遵循RESTful设计原则，主要包括以下特点：

1. **资源导向**: API围绕资源设计，如用户、幻灯片、主题等
2. **HTTP方法**: 使用标准HTTP方法表示操作（GET、POST、PUT、DELETE等）
3. **状态码**: 使用标准HTTP状态码表示请求结果
4. **版本控制**: 通过URL路径进行API版本控制
5. **认证授权**: 使用JWT进行API认证和授权

### 5.3 核心服务模块

#### 5.3.1 认证服务

负责用户认证和授权，包括登录、注册、密码重置等功能。

#### 5.3.2 幻灯片服务

负责幻灯片的创建、编辑、保存和导出，是系统的核心服务。

#### 5.3.3 文件服务

负责文件的上传、存储和访问，包括文档、图片等资源的管理。

#### 5.3.4 AI服务

集成AI模型，提供内容生成、图像生成和布局优化等功能。

### 5.4 AI服务与模型配置

AI服务是系统的核心驱动力，其设计需要高度灵活和可追溯。

#### 5.4.1 可配置的AI模型

为了适应不同成本和质量的需求，系统支持配置多个文本和图像生成模型。

- **配置方式**: 在 `backend/app/core/config.py` 中通过环境变量进行配置。支持为文本和图像分别配置多个模型选项。

  ```python
  # 示例 .env 文件
  TEXT_MODELS='[{"name": "GPT-4o", "api_key": "sk-...", "base_url": "..."}, {"name": "GPT-3.5-Turbo", "api_key": "sk-..."}]'
  IMAGE_MODELS='[{"name": "DALL-E-3", "api_key": "sk-...", "base_url": "..."}, {"name": "DALL-E-2", "api_key": "sk-..."}]'
  ```

- **数据库存储**: 用户在前端选择的模型偏好可以存储在 `User` 表的 `preferences` (JSONB) 字段中。

- **API交互**: 前端在调用生成类API时，可以传递 `model_name` 参数来指定本次调用使用的模型。

#### 5.4.2 实验跟踪与调试 (MLflow)

为了记录和调试与大模型的交互过程，系统集成 **MLflow**。

- **集成位置**: 在 `app/ai/` 模块的生成器函数中，使用 `mlflow.start_run()` 来包裹每一次与LLM的交互。
- **记录内容**:
  - **参数 (Parameters)**: 记录使用的模型名称、温度(temperature)、最大令牌数(max_tokens)等。
  - **输入 (Input)**: 记录格式化后的完整Prompt。
  - **输出 (Output)**: 记录LLM返回的原始文本或图像URL。
  - **指标 (Metrics)**: 记录调用耗时、Token消耗等性能指标。
- **数据存储**: MLflow的实验数据将保存到 `workspace/mlflow_data/` 目录下，方便本地回溯和分析。

#### 5.4.3 模板化Prompt管理 (Jinja2)

为了实现Prompt的快速迭代和维护，系统采用Jinja2模板引擎管理所有提示词。

- **目录结构**: 所有Prompt模板文件统一存放在 `backend/app/prompts/` 目录下，并按功能进行子目录划分。
- **使用方式**: 在AI服务中，通过加载指定的`.jinja2`模板文件，并传入动态参数（如用户输入、上下文信息）来动态生成最终的Prompt。

  ```python
  # 示例: content_generator.py
  from jinja2 import Environment, FileSystemLoader

  env = Environment(loader=FileSystemLoader('app/prompts/content'))
  template = env.get_template('summarize.jinja2')
  prompt = template.render(text="用户输入的原始文本")
  ```

### 5.5 流式输出与实时生成

系统采用Server-Sent Events (SSE) 技术实现幻灯片生成过程的流式输出，为用户提供实时的生成进度反馈和打字机效果。

#### 5.5.1 SSE实现架构

**技术栈选择**：
- 后端：FastAPI的StreamingResponse + SSE协议
- 前端：EventSource API + React Hooks
- 消息格式：JSON格式的结构化消息

**核心组件**：

1. **SSE响应模型** (`backend/app/schemas/sse.py`)：
   ```python
   from pydantic import BaseModel
   import json
   
   class SSEResponse(BaseModel):
       event: str
       data: str
       
       def to_string(self):
           return f"event: {self.event}\ndata: {self.data}\n\n"
   
   class SSEStatusResponse(BaseModel):
       status: str
       
       def to_string(self):
           return SSEResponse(
               event="status", 
               data=json.dumps({"type": "status", "status": self.status})
           ).to_string()
   
   class SSEChunkResponse(BaseModel):
       chunk: str
       slide_index: int = None
       element_type: str = None  # "title", "content", "image"
       
       def to_string(self):
           return SSEResponse(
               event="chunk",
               data=json.dumps({
                   "type": "chunk",
                   "chunk": self.chunk,
                   "slide_index": self.slide_index,
                   "element_type": self.element_type
               })
           ).to_string()
   
   class SSECompleteResponse(BaseModel):
       presentation_data: dict
       
       def to_string(self):
           return SSEResponse(
               event="complete",
               data=json.dumps({
                   "type": "complete",
                   "presentation": self.presentation_data
               })
           ).to_string()
   ```

2. **流式生成API端点** (`backend/app/api/v1/endpoints/presentations.py`)：
   ```python
   @router.get("/generate/stream")
   async def generate_presentation_stream(
       presentation_id: str,
       session_token: str,
       current_user: User = Depends(get_current_user)
   ):
       return StreamingResponse(
           presentation_generator.generate_stream(
               presentation_id, 
               session_token, 
               current_user.id
           ),
           media_type="text/event-stream",
           headers={
               "Cache-Control": "no-cache",
               "Connection": "keep-alive",
               "Access-Control-Allow-Origin": "*",
               "Access-Control-Allow-Headers": "Cache-Control"
           }
       )
   ```

#### 5.5.2 生成流程设计

**多阶段流式生成**：

1. **内容生成阶段**：
   - 流式输出大纲生成过程
   - 逐条显示幻灯片标题
   - 实时展示内容生成进度

2. **内容细化阶段**：
   - 对每张幻灯片逐个生成详细内容
   - 支持打字机效果的文本流式输出
   - 动态更新生成状态

3. **图像生成阶段**：
   - 并发生成多张图片
   - 实时反馈图片生成进度
   - 图片生成完成后立即推送URL

**生成器核心逻辑** (`backend/app/services/presentation_generator.py`)：
```python
async def generate_stream(
    self, 
    presentation_id: str, 
    session_token: str, 
    user_id: str
):
    # 1. 状态初始化
    yield SSEStatusResponse(status="正在分析输入内容...").to_string()
    
    # 2. 大纲生成（流式输出）
    yield SSEStatusResponse(status="正在生成幻灯片大纲...").to_string()
    async for chunk in self.ai_service.generate_outline_stream(prompt):
        yield SSEChunkResponse(
            chunk=chunk.content,
            element_type="outline"
        ).to_string()
    
    # 3. 内容生成（逐张幻灯片）
    for slide_index, slide_title in enumerate(outline.titles):
        yield SSEStatusResponse(
            status=f"正在生成第 {slide_index + 1} 张幻灯片..."
        ).to_string()
        
        # 流式生成幻灯片内容
        async for chunk in self.ai_service.generate_slide_content_stream(
            slide_title, context
        ):
            yield SSEChunkResponse(
                chunk=chunk.content,
                slide_index=slide_index,
                element_type="content"
            ).to_string()
    
    # 4. 图像生成（并发处理）
    yield SSEStatusResponse(status="正在生成配图...").to_string()
    image_tasks = []
    for slide_data in slides_data:
        for image_prompt in slide_data.image_prompts:
            task = self.ai_service.generate_image_async(image_prompt)
            image_tasks.append(task)
    
    # 等待图像生成完成，实时推送结果
    for completed_task in asyncio.as_completed(image_tasks):
        image_result = await completed_task
        yield SSEChunkResponse(
            chunk=image_result.url,
            element_type="image"
        ).to_string()
    
    # 5. 完成响应
    yield SSECompleteResponse(
        presentation_data=final_presentation.dict()
    ).to_string()
```

#### 5.5.3 会话管理

为了支持长时间的生成过程和断线重连，系统实现了会话管理机制：

1. **会话存储**：
   - 使用Redis存储生成会话数据
   - 会话包含用户输入、生成进度、中间结果
   - 支持会话过期和自动清理

2. **断线重连**：
   - 前端检测连接断开后自动重连
   - 后端支持从中断点继续生成
   - 保证生成过程的连续性

## 6. 数据库设计

### 6.1 实体关系图

```mermaid
erDiagram
    User ||--o{ Presentation : creates
    User {
        uuid id PK
        string email
        string hashed_password
        string full_name
        datetime created_at
        boolean is_active
        boolean is_superuser
    }
    
    Presentation ||--o{ Slide : contains
    Presentation {
        uuid id PK
        string title
        string description
        uuid user_id FK
        datetime created_at
        datetime updated_at
        jsonb theme_settings
        boolean is_public
    }
    
    Slide {
        uuid id PK
        uuid presentation_id FK
        integer slide_index
        integer layout_type
        jsonb content
        jsonb styles
        datetime created_at
        datetime updated_at
    }
    
    Theme {
        uuid id PK
        string name
        string description
        jsonb color_scheme
        jsonb font_settings
        boolean is_system
        uuid created_by FK
    }
    
    SharedPresentation {
        uuid id PK
        uuid presentation_id FK
        string access_token
        string permission_level
        datetime expires_at
        datetime created_at
    }
    
    User ||--o{ Theme : creates
    Presentation }o--o| Theme : uses
```

### 6.2 数据库表设计

#### 6.2.1 用户表 (users)

| 字段名 | 类型 | 说明 | 约束 |
|-------|------|------|------|
| id | UUID | 用户ID | 主键 |
| email | VARCHAR(255) | 电子邮箱 | 唯一, 非空 |
| hashed_password | VARCHAR(255) | 加密密码 | 非空 |
| full_name | VARCHAR(255) | 用户全名 | 非空 |
| created_at | TIMESTAMP | 创建时间 | 非空, 默认当前时间 |
| is_active | BOOLEAN | 是否激活 | 非空, 默认true |
| is_superuser | BOOLEAN | 是否超级管理员 | 非空, 默认false |

#### 6.2.2 幻灯片表 (presentations)

| 字段名 | 类型 | 说明 | 约束 |
|-------|------|------|------|
| id | UUID | 幻灯片ID | 主键 |
| title | VARCHAR(255) | 标题 | 非空 |
| description | TEXT | 描述 | 可空 |
| user_id | UUID | 创建用户ID | 外键(users.id) |
| created_at | TIMESTAMP | 创建时间 | 非空, 默认当前时间 |
| updated_at | TIMESTAMP | 更新时间 | 非空, 默认当前时间 |
| theme_settings | JSONB | 主题设置 | 可空 |
| is_public | BOOLEAN | 是否公开 | 非空, 默认false |

#### 6.2.3 幻灯片页表 (slides)

| 字段名 | 类型 | 说明 | 约束 |
|-------|------|------|------|
| id | UUID | 页面ID | 主键 |
| presentation_id | UUID | 所属幻灯片ID | 外键(presentations.id) |
| slide_index | INTEGER | 页面索引 | 非空 |
| layout_type | INTEGER | 布局类型 | 非空 |
| content | JSONB | 内容数据 | 非空 |
| styles | JSONB | 样式数据 | 可空 |
| created_at | TIMESTAMP | 创建时间 | 非空, 默认当前时间 |
| updated_at | TIMESTAMP | 更新时间 | 非空, 默认当前时间 |

#### 6.2.4 主题表 (themes)

| 字段名 | 类型 | 说明 | 约束 |
|-------|------|------|------|
| id | UUID | 主题ID | 主键 |
| name | VARCHAR(255) | 主题名称 | 非空 |
| description | TEXT | 主题描述 | 可空 |
| color_scheme | JSONB | 配色方案 | 非空 |
| font_settings | JSONB | 字体设置 | 非空 |
| is_system | BOOLEAN | 是否系统主题 | 非空, 默认false |
| created_by | UUID | 创建用户ID | 外键(users.id), 可空 |

#### 6.2.5 分享表 (shared_presentations)

| 字段名 | 类型 | 说明 | 约束 |
|-------|------|------|------|
| id | UUID | 分享ID | 主键 |
| presentation_id | UUID | 幻灯片ID | 外键(presentations.id) |
| access_token | VARCHAR(255) | 访问令牌 | 非空, 唯一 |
| permission_level | VARCHAR(50) | 权限级别 | 非空, 默认'view' |
| expires_at | TIMESTAMP | 过期时间 | 可空 |
| created_at | TIMESTAMP | 创建时间 | 非空, 默认当前时间 |

### 6.3 核心数据结构

#### 6.3.1 幻灯片类型系统

系统定义了9种不同的幻灯片布局类型，每种类型对应特定的内容结构和视觉表现：

```python
from enum import Enum

class SlideType(Enum):
    TYPE1 = 1  # 标题 + 描述 + 图片
    TYPE2 = 2  # 标题 + 项目列表  
    TYPE3 = 3  # 标题 + 项目列表 + 图片
    TYPE4 = 4  # 标题 + 项目列表 + 多图片
    TYPE5 = 5  # 标题 + 描述 + 图表
    TYPE6 = 6  # 标题 + 描述 + 项目列表
    TYPE7 = 7  # 标题 + 项目列表 + 图标
    TYPE8 = 8  # 标题 + 描述 + 项目列表 + 图标
    TYPE9 = 9  # 标题 + 项目列表 + 图表
```

#### 6.3.2 基础数据模型

**演示文稿模型 (Presentation)**:
```python
class PresentationModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str                                    # 演示文稿标题
    description: Optional[str] = None             # 演示文稿描述
    user_id: str                                  # 创建用户ID
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    # 生成配置
    prompt: Optional[str] = None                  # 用户输入的原始提示词
    n_slides: int                                 # 幻灯片总数
    language: str = "zh-CN"                       # 语言设置
    summary: Optional[str] = None                 # AI生成的内容摘要
    
    # 主题和样式
    theme_settings: Optional[ThemeModel] = None   # 主题配置
    
    # 元数据
    thumbnail: Optional[str] = None               # 缩略图路径
    is_public: bool = False                       # 是否公开
    titles: Optional[List[str]] = None            # AI生成的候选标题
    
    # 扩展数据
    generation_metadata: Optional[dict] = None    # 生成过程的元数据
```

**幻灯片模型 (Slide)**:
```python
class SlideModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    presentation_id: str                          # 所属演示文稿ID
    slide_index: int                              # 在演示文稿中的索引位置
    
    # 布局配置
    layout_type: SlideType                        # 幻灯片类型(1-9)
    design_index: Optional[int] = None            # 设计变体索引
    
    # 内容数据
    content: SlideContentUnion                    # 根据类型变化的内容
    
    # 资源文件
    images: Optional[List[str]] = None            # 关联的图片路径列表
    icons: Optional[List[str]] = None             # 关联的图标路径列表
    
    # 样式属性
    styles: Optional[SlideStyleModel] = None      # 自定义样式
    properties: Optional[dict] = None             # 布局属性配置
    
    # 时间戳
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    @property
    def images_count(self) -> int:
        """计算需要的图片数量"""
        if not hasattr(self.content, "image_prompts"):
            return 0
        return len(self.content.image_prompts or [])
    
    @property
    def icons_count(self) -> int:
        """计算需要的图标数量"""
        if not hasattr(self.content, "icon_queries"):
            return 0
        return len(self.content.icon_queries or [])
```

#### 6.3.3 内容类型模型

**基础内容模型**:
```python
class SlideContentModel(BaseModel):
    """所有幻灯片内容的基类"""
    title: str                                    # 幻灯片标题

class HeadingModel(BaseModel):
    """项目列表中的单个项目"""
    heading: str                                  # 项目标题
    description: str                              # 项目描述

class IconQueryModel(BaseModel):
    """图标查询模型"""
    queries: List[str]                            # 图标搜索关键词列表
```

**具体内容类型**:

**Type1 - 标题+描述+图片**:
```python
class Type1Content(SlideContentModel):
    body: str                                     # 主要描述文本
    image_prompts: List[str]                      # 图片生成提示词列表
```

**Type2 - 标题+项目列表**:
```python
class Type2Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
```

**Type3 - 标题+项目列表+图片**:
```python
class Type3Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
    image_prompts: List[str]                      # 图片生成提示词列表
```

**Type4 - 标题+项目列表+多图片**:
```python
class Type4Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
    image_prompts: List[str]                      # 多个图片生成提示词
```

**Type5 - 标题+描述+图表**:
```python
class Type5Content(SlideContentModel):
    body: str                                     # 描述文本
    graph: ChartModel                             # 图表数据模型
```

**Type6 - 标题+描述+项目列表**:
```python
class Type6Content(SlideContentModel):
    description: str                              # 主要描述
    body: List[HeadingModel]                      # 项目列表
```

**Type7 - 标题+项目列表+图标**:
```python
class Type7Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
    icon_queries: List[IconQueryModel]            # 图标查询列表
```

**Type8 - 标题+描述+项目列表+图标**:
```python
class Type8Content(SlideContentModel):
    description: str                              # 主要描述
    body: List[HeadingModel]                      # 项目列表
    icon_queries: List[IconQueryModel]            # 图标查询列表
```

**Type9 - 标题+项目列表+图表**:
```python
class Type9Content(SlideContentModel):
    body: List[HeadingModel]                      # 项目列表
    graph: ChartModel                             # 图表数据模型
```

**内容类型映射**:
```python
SlideContentUnion = Union[
    Type1Content, Type2Content, Type3Content, Type4Content, Type5Content,
    Type6Content, Type7Content, Type8Content, Type9Content
]

CONTENT_TYPE_MAPPING = {
    SlideType.TYPE1: Type1Content,
    SlideType.TYPE2: Type2Content,
    SlideType.TYPE3: Type3Content,
    SlideType.TYPE4: Type4Content,
    SlideType.TYPE5: Type5Content,
    SlideType.TYPE6: Type6Content,
    SlideType.TYPE7: Type7Content,
    SlideType.TYPE8: Type8Content,
    SlideType.TYPE9: Type9Content,
}
```

#### 6.3.4 图表数据模型

**图表类型枚举**:
```python
class ChartType(Enum):
    PIE = "pie"          # 饼图
    BAR = "bar"          # 柱状图
    LINE = "line"        # 折线图
    SCATTER = "scatter"  # 散点图
    BUBBLE = "bubble"    # 气泡图
    TABLE = "table"      # 表格
```

**基础数据点模型**:
```python
class DataPoint(BaseModel):
    x: float
    y: float
    
    def to_list(self) -> List[float]:
        return [self.x, self.y]

class DataPointWithRadius(DataPoint):
    radius: Optional[float] = None
```

**图表系列数据模型**:
```python
class BarSeriesModel(BaseModel):
    name: str                                     # 系列名称
    data: List[float] = Field(
        description="数值数据，不包含文本"
    )

class LineSeriesModel(BaseModel):
    name: str                                     # 系列名称  
    data: List[float] = Field(
        description="数值数据，不包含文本"
    )

class PieSeriesModel(BaseModel):
    data: List[float]                             # 饼图数据值

class ScatterSeriesModel(BaseModel):
    name: str                                     # 系列名称
    points: List[DataPoint]                       # 坐标点列表

class BubbleSeriesModel(BaseModel):
    name: str                                     # 系列名称
    points: List[DataPointWithRadius]             # 带半径的坐标点
```

**图表数据模型**:
```python
class BarChartDataModel(BaseModel):
    categories: List[str]                         # X轴类别
    series: List[BarSeriesModel] = Field(
        description="最多3个数据系列",
        max_length=3
    )

class LineChartDataModel(BaseModel):
    categories: List[str]                         # X轴类别
    series: List[LineSeriesModel] = Field(
        description="最多3个数据系列",
        max_length=3
    )

class PieChartDataModel(BaseModel):
    categories: List[str]                         # 分类标签
    series: List[PieSeriesModel] = Field(
        description="饼图只能有一个数据系列",
        min_length=1,
        max_length=1
    )

class ScatterChartDataModel(BaseModel):
    series: List[ScatterSeriesModel]

class BubbleChartDataModel(BaseModel):
    series: List[BubbleSeriesModel]

class TableDataModel(BaseModel):
    categories: List[str]                         # 表头
    series: List[BarSeriesModel]                  # 行数据
```

**图表模型**:
```python
ChartDataUnion = Union[
    BarChartDataModel, LineChartDataModel, PieChartDataModel,
    ScatterChartDataModel, BubbleChartDataModel, TableDataModel
]

class ChartModel(BaseModel):
    id: Optional[str] = None
    name: str                                     # 图表名称
    type: ChartType                               # 图表类型
    unit: Optional[str] = Field(
        default=None,
        description="数据单位，如：%, kg, 万元等"
    )
    data: ChartDataUnion                          # 图表数据
    style: Optional[dict] = None                  # 自定义样式
    presentation_id: Optional[str] = None         # 所属演示文稿ID
```

#### 6.3.5 主题和样式模型

**主题配置模型**:
```python
class ThemeModel(BaseModel):
    name: str = "默认主题"                         # 主题名称
    description: Optional[str] = None             # 主题描述
    
    # 颜色配置
    colors: ColorSchemeModel                      # 配色方案
    
    # 字体配置  
    fonts: FontSettingsModel                      # 字体设置
    
    # 布局样式
    styles: LayoutStyleModel                      # 布局样式
    
    # 元数据
    is_system: bool = False                       # 是否为系统预设主题
    created_by: Optional[str] = None              # 创建者用户ID
    preview_url: Optional[str] = None             # 预览图URL

class ColorSchemeModel(BaseModel):
    primary: str = "#4339e6"                      # 主色调
    secondary: str = "#f5f7fb"                    # 次要颜色  
    accent: str = "#ff5722"                       # 强调色
    background: str = "#ffffff"                   # 背景色
    text: str = "#333333"                         # 文本颜色
    text_secondary: str = "#666666"               # 次要文本颜色
    border: str = "#e5e7eb"                       # 边框颜色
    success: str = "#10b981"                      # 成功色
    warning: str = "#f59e0b"                      # 警告色
    error: str = "#ef4444"                        # 错误色

class FontSettingsModel(BaseModel):
    heading: FontConfigModel                      # 标题字体
    body: FontConfigModel                         # 正文字体
    code: Optional[FontConfigModel] = None        # 代码字体

class FontConfigModel(BaseModel):
    family: str = "Inter"                         # 字体族
    weight: int = 400                             # 字体粗细
    size: int = 16                                # 字体大小
    line_height: float = 1.5                     # 行高

class LayoutStyleModel(BaseModel):
    border_radius: str = "8px"                    # 圆角半径
    spacing: str = "16px"                         # 间距
    shadow: str = "0 1px 3px rgba(0,0,0,0.1)"   # 阴影
    padding: str = "24px"                         # 内边距
    margin: str = "16px"                          # 外边距
```

**幻灯片样式模型**:
```python
class SlideStyleModel(BaseModel):
    background_color: Optional[str] = None        # 背景颜色
    background_image: Optional[str] = None        # 背景图片
    text_color: Optional[str] = None              # 文本颜色
    font_family: Optional[str] = None             # 字体族
    font_size: Optional[int] = None               # 字体大小
    alignment: str = "left"                       # 文本对齐方式
    padding: Optional[str] = None                 # 内边距
    animation: Optional[str] = None               # 动画效果
```

#### 6.3.6 生成会话模型

**生成会话模型**:
```python
class GenerationSessionModel(BaseModel):
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    presentation_id: str                          # 关联的演示文稿ID
    user_id: str                                  # 用户ID
    
    # 生成配置
    generation_request: GenerationRequestModel   # 生成请求参数
    
    # 状态信息
    status: GenerationStatus                      # 生成状态
    progress: int = 0                             # 进度百分比
    current_step: str = ""                        # 当前步骤描述
    
    # 时间信息
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    estimated_completion: Optional[datetime] = None
    
    # 结果数据
    generated_slides: List[SlideModel] = []       # 已生成的幻灯片
    error_message: Optional[str] = None           # 错误信息
    
    # 会话配置
    expires_at: datetime = Field(
        default_factory=lambda: datetime.now() + timedelta(hours=24)
    )

class GenerationStatus(Enum):
    PENDING = "pending"                           # 待开始
    ANALYZING = "analyzing"                       # 分析中
    GENERATING_OUTLINE = "generating_outline"     # 生成大纲
    GENERATING_CONTENT = "generating_content"     # 生成内容
    GENERATING_IMAGES = "generating_images"       # 生成图片
    COMPLETED = "completed"                       # 已完成
    FAILED = "failed"                             # 失败
    CANCELLED = "cancelled"                       # 已取消

class GenerationRequestModel(BaseModel):
    prompt: str                                   # 生成提示词
    slide_count: int                              # 幻灯片数量
    language: str = "zh-CN"                       # 语言
    theme: Optional[str] = None                   # 主题ID
    include_images: bool = True                   # 是否包含图片
    include_charts: bool = False                  # 是否包含图表
    text_model: str = "GPT-4o"                   # 文本生成模型
    image_model: str = "DALL-E-3"                # 图像生成模型
```

#### 6.3.7 文件和资源模型

**文件模型**:
```python
class FileModel(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    file_name: str                                # 原始文件名
    file_path: str                                # 存储路径
    file_size: int                                # 文件大小(字节)
    mime_type: str                                # MIME类型
    file_type: FileType                           # 文件类型分类
    
    # 关联信息
    user_id: str                                  # 上传用户ID
    presentation_id: Optional[str] = None         # 关联的演示文稿ID
    slide_id: Optional[str] = None                # 关联的幻灯片ID
    
    # 元数据
    metadata: Optional[dict] = None               # 文件元数据
    thumbnail_path: Optional[str] = None          # 缩略图路径
    
    # 时间信息
    uploaded_at: datetime = Field(default_factory=datetime.now)
    accessed_at: Optional[datetime] = None

class FileType(Enum):
    IMAGE = "image"                               # 图片文件
    DOCUMENT = "document"                         # 文档文件
    AUDIO = "audio"                               # 音频文件
    VIDEO = "video"                               # 视频文件
    ARCHIVE = "archive"                           # 压缩文件
    OTHER = "other"                               # 其他类型
```

#### 6.3.8 数据验证和约束

**数据验证规则**:
```python
from pydantic import validator, Field

class SlideModel(BaseModel):
    # ... 其他字段
    
    @validator('slide_index')
    def validate_slide_index(cls, v):
        if v < 0:
            raise ValueError('幻灯片索引不能为负数')
        return v
    
    @validator('layout_type')
    def validate_layout_type(cls, v):
        if v not in range(1, 10):
            raise ValueError('幻灯片类型必须在1-9范围内')
        return v

class ChartModel(BaseModel):
    # ... 其他字段
    
    @validator('name')
    def validate_name(cls, v):
        if len(v.strip()) == 0:
            raise ValueError('图表名称不能为空')
        return v.strip()
```

#### 6.3.9 API数据传输模型

**请求模型**:
```python
class GeneratePresentationRequest(BaseModel):
    prompt: str                                   # 生成提示词
    slide_count: int = Field(ge=1, le=20)        # 幻灯片数量(1-20)
    language: str = "zh-CN"                       # 语言设置
    documents: Optional[List[str]] = []           # 文档路径列表
    images: Optional[List[str]] = []              # 图片路径列表
    theme_id: Optional[str] = None                # 主题ID
    include_images: bool = True                   # 是否生成图片
    include_charts: bool = False                  # 是否包含图表
    text_model: str = "GPT-4o"                   # 文本生成模型
    image_model: str = "DALL-E-3"                # 图像生成模型

class EditSlideRequest(BaseModel):
    presentation_id: str                          # 演示文稿ID
    slide_index: int                              # 幻灯片索引
    edit_prompt: str                              # 编辑指令
    target_element: Optional[str] = None          # 目标元素类型

class UpdateThemeRequest(BaseModel):
    presentation_id: str                          # 演示文稿ID
    theme: ThemeModel                             # 新主题配置
```

**响应模型**:
```python
class PresentationResponse(BaseModel):
    presentation: PresentationModel              # 演示文稿信息
    slides: List[SlideModel]                     # 幻灯片列表
    total_slides: int                            # 总幻灯片数
    
class GenerationStatusResponse(BaseModel):
    session_id: str                              # 会话ID
    status: GenerationStatus                     # 生成状态
    progress: int                                # 进度百分比
    current_step: str                            # 当前步骤
    estimated_time: Optional[int] = None         # 预估剩余时间(秒)
    
class FileUploadResponse(BaseModel):
    file_id: str                                 # 文件ID
    file_path: str                               # 文件路径
    file_size: int                               # 文件大小
    uploaded_at: datetime                        # 上传时间
```

#### 6.3.10 前端TypeScript类型定义

**基础接口类型**:
```typescript
interface Presentation {
  id: string;
  title: string;
  description?: string;
  user_id: string;
  created_at: string;
  updated_at: string;
  
  // 生成配置
  prompt?: string;
  n_slides: number;
  language: string;
  summary?: string;
  
  // 主题和元数据
  theme_settings?: Theme;
  thumbnail?: string;
  is_public: boolean;
  titles?: string[];
  
  // 扩展数据
  generation_metadata?: Record<string, any>;
}

interface Slide {
  id: string;
  presentation_id: string;
  slide_index: number;
  
  // 布局配置
  layout_type: SlideType;
  design_index?: number;
  
  // 内容和资源
  content: SlideContent;
  images?: string[];
  icons?: string[];
  
  // 样式
  styles?: SlideStyle;
  properties?: Record<string, any>;
  
  // 时间戳
  created_at: string;
  updated_at: string;
}

enum SlideType {
  TYPE1 = 1, TYPE2 = 2, TYPE3 = 3, TYPE4 = 4, TYPE5 = 5,
  TYPE6 = 6, TYPE7 = 7, TYPE8 = 8, TYPE9 = 9
}
```

**内容类型定义**:
```typescript
interface SlideContent {
  title: string;
  body?: string | HeadingItem[];
  description?: string;
  image_prompts?: string[];
  icon_queries?: IconQuery[];
  graph?: ChartData;
}

interface HeadingItem {
  heading: string;
  description: string;
}

interface IconQuery {
  queries: string[];
}
```

**图表数据类型**:
```typescript
interface ChartData {
  id?: string;
  name: string;
  type: ChartType;
  unit?: string;
  data: ChartDataset;
  style?: Record<string, any>;
  presentation_id?: string;
}

enum ChartType {
  PIE = 'pie',
  BAR = 'bar', 
  LINE = 'line',
  SCATTER = 'scatter',
  BUBBLE = 'bubble',
  TABLE = 'table'
}

interface ChartDataset {
  categories: string[];
  series: ChartSeries[];
}

interface ChartSeries {
  name: string;
  data: number[] | DataPoint[] | DataPointWithRadius[];
}

interface DataPoint {
  x: number;
  y: number;
}

interface DataPointWithRadius extends DataPoint {
  radius?: number;
}
```

**主题和样式类型**:
```typescript
interface Theme {
  name: string;
  description?: string;
  colors: ColorScheme;
  fonts: FontSettings;
  styles: LayoutStyle;
  is_system: boolean;
  created_by?: string;
  preview_url?: string;
}

interface ColorScheme {
  primary: string;
  secondary: string;
  accent: string;
  background: string;
  text: string;
  text_secondary: string;
  border: string;
  success: string;
  warning: string;
  error: string;
}

interface FontSettings {
  heading: FontConfig;
  body: FontConfig;
  code?: FontConfig;
}

interface FontConfig {
  family: string;
  weight: number;
  size: number;
  line_height: number;
}
```

#### 6.3.11 数据关系和约束规则

**主要数据关系**:
```
┌─────────────────┐    1:N    ┌─────────────────┐
│   Presentation  │ --------→ │      Slide      │
└─────────────────┘           └─────────────────┘
         │                             │
         │ 1:N                         │ N:M
         ↓                             ↓
┌─────────────────┐           ┌─────────────────┐
│      File       │           │      Chart      │
└─────────────────┘           └─────────────────┘
         │
         │ N:1
         ↓
┌─────────────────┐
│      User       │
└─────────────────┘
```

**业务约束规则**:
```python
class BusinessConstraints:
    """业务规则和约束定义"""
    
    # 演示文稿约束
    MAX_SLIDES_PER_PRESENTATION = 20              # 单个演示文稿最大幻灯片数
    MIN_SLIDES_PER_PRESENTATION = 1               # 单个演示文稿最小幻灯片数
    MAX_TITLE_LENGTH = 200                        # 标题最大长度
    MAX_DESCRIPTION_LENGTH = 1000                 # 描述最大长度
    
    # 幻灯片约束
    MAX_IMAGES_PER_SLIDE = 4                      # 单张幻灯片最大图片数
    MAX_ICONS_PER_SLIDE = 8                       # 单张幻灯片最大图标数
    MAX_HEADING_ITEMS = 6                         # 最大标题项目数
    
    # 图表约束
    MAX_CHART_SERIES = 3                          # 图表最大系列数
    MAX_CHART_CATEGORIES = 10                     # 图表最大分类数
    
    # 文件约束
    MAX_FILE_SIZE = 10 * 1024 * 1024             # 最大文件大小(10MB)
    ALLOWED_IMAGE_TYPES = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    ALLOWED_DOCUMENT_TYPES = ['.pdf', '.docx', '.doc', '.txt', '.md']
    
    # 生成约束
    MAX_GENERATION_TIME = 300                     # 最大生成时间(秒)
    SESSION_TIMEOUT = 24 * 60 * 60               # 会话超时时间(24小时)
```

**数据完整性检查**:
```python
class DataIntegrityChecker:
    """数据完整性检查器"""
    
    @staticmethod
    def validate_presentation(presentation: PresentationModel) -> bool:
        """验证演示文稿数据完整性"""
        # 检查必填字段
        if not presentation.title or not presentation.user_id:
            return False
        
        # 检查幻灯片数量
        if not (BusinessConstraints.MIN_SLIDES_PER_PRESENTATION <= 
                presentation.n_slides <= 
                BusinessConstraints.MAX_SLIDES_PER_PRESENTATION):
            return False
        
        return True
    
    @staticmethod
    def validate_slide(slide: SlideModel) -> bool:
        """验证幻灯片数据完整性"""
        # 检查索引范围
        if slide.slide_index < 0:
            return False
        
        # 检查内容类型匹配
        if slide.layout_type not in CONTENT_TYPE_MAPPING:
            return False
        
        # 检查图片数量
        if slide.images and len(slide.images) > BusinessConstraints.MAX_IMAGES_PER_SLIDE:
            return False
        
        return True
    
    @staticmethod
    def validate_chart(chart: ChartModel) -> bool:
        """验证图表数据完整性"""
        # 检查系列数量
        if hasattr(chart.data, 'series') and len(chart.data.series) > BusinessConstraints.MAX_CHART_SERIES:
            return False
        
        # 检查分类数量
        if hasattr(chart.data, 'categories') and len(chart.data.categories) > BusinessConstraints.MAX_CHART_CATEGORIES:
            return False
        
        return True
```

这套核心数据结构为AI幻灯片助手提供了完整的数据建模能力，支持：

1. **灵活的内容类型系统** - 9种不同的幻灯片布局
2. **丰富的图表支持** - 6种图表类型和完整的数据模型  
3. **强大的主题系统** - 可自定义的颜色、字体和样式
4. **完整的生成流程** - 支持流式生成和状态管理
5. **文件资源管理** - 统一的文件上传和存储模型
6. **数据完整性保障** - 详细的验证规则和约束
7. **类型安全保障** - 前后端统一的类型定义系统
8. **业务规则约束** - 明确的业务逻辑和数据约束

## 7. 部署架构

### 7.1 Docker容器化部署

系统采用Docker Compose进行容器编排，主要包括以下服务：

```yaml
# docker-compose.yml
version: '3.8'

services:
  frontend:
    build:
      context: .
      dockerfile: docker/frontend/Dockerfile
    ports:
      - "3000:3000"
    depends_on:
      - backend
    env_file:
      - .env
    environment:
      - NEXT_PUBLIC_API_URL=http://backend:8000/api/v1

  backend:
    build:
      context: .
      dockerfile: docker/backend/Dockerfile
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    env_file:
      - .env
    volumes:
      - ./workspace/uploads:/app/uploads
      - ./workspace/log:/app/log
      - ./workspace/mlflow_data:/app/mlflow_data

  postgres:
    image: postgres:15
    volumes:
      - ./workspace/db_data:/var/lib/postgresql/data
      - ./init_data/sql:/docker-entrypoint-initdb.d
    env_file:
      - .env
    environment:
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=${DB_NAME}

  redis:
    image: redis:7
    volumes:
      - ./workspace/redis_data:/data
    command: redis-server --appendonly yes

  worker:
    build:
      context: .
      dockerfile: docker/worker/Dockerfile
    depends_on:
      - backend
      - redis
    env_file:
      - .env
    volumes:
      - ./workspace/log:/app/log
      - ./workspace/mlflow_data:/app/mlflow_data
      - ./workspace/uploads:/app/uploads

  nginx:
    build:
      context: .
      dockerfile: docker/nginx/Dockerfile
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./docker/nginx/nginx.conf:/etc/nginx/conf.d/default.conf
      - ./workspace/uploads:/usr/share/nginx/uploads
    depends_on:
      - frontend
      - backend

volumes:
  postgres_data:
  redis_data:
```

### 7.2 数据持久化策略

为确保数据安全和系统稳定性，所有持久化数据统一存储在 `workspace/` 目录下：

1. **数据库数据持久化**：
   - PostgreSQL数据存储在 `workspace/db_data/` 目录
   - Redis数据存储在 `workspace/redis_data/` 目录
   - 支持数据备份和恢复，通过 `scripts/backup.sh` 脚本实现

2. **应用数据持久化**：
   - 用户上传文件：`workspace/uploads/`
   - 系统日志文件：`workspace/log/`
   - AI实验数据：`workspace/mlflow_data/`

3. **数据目录权限配置**：
   ```bash
   # 确保Docker容器有适当的权限访问workspace目录
   chmod -R 755 workspace/
   chown -R 1000:1000 workspace/  # 根据容器用户调整
   ```

### 7.3 环境变量与配置管理

系统采用集中的配置管理策略，确保不同环境下的配置安全和灵活：

1. **环境变量文件**：
   - 项目根目录的 `.env` 为当前环境的实际配置文件
   - `config/` 目录下保存各环境的配置模板：
     - `.env.example`: 所有可配置项的示例和说明
     - `development.env`: 开发环境配置模板
     - `production.env`: 生产环境配置模板
     - `test.env`: 测试环境配置模板
   - 敏感信息（如API密钥、数据库密码）不应提交到版本控制系统

2. **配置文件加载流程**：
   - 系统启动时，首先加载默认配置
   - 然后根据 `APP_ENV` 环境变量加载对应环境的配置
   - 最后加载运行时环境变量，覆盖文件中的配置

3. **主要配置项**：

   ```
   # 基础配置
   APP_ENV=production                    # 环境：development, test, production
   APP_DEBUG=false                       # 是否开启调试模式
   
   # 数据库配置
   DB_HOST=postgres                      # 数据库主机
   DB_PORT=5432                          # 数据库端口
   DB_USER=ai_ppt_user                   # 数据库用户名
   DB_PASSWORD=secure_password           # 数据库密码
   DB_NAME=ai_ppt_db                     # 数据库名称
   
   # Redis配置
   REDIS_HOST=redis                      # Redis主机
   REDIS_PORT=6379                       # Redis端口
   REDIS_DB=0                            # Redis数据库索引
   
   # AI模型配置
   TEXT_MODELS='[{"name": "GPT-4o", "api_key": "sk-...", "base_url": "..."}, {"name": "GPT-3.5-Turbo", "api_key": "sk-..."}]'
   IMAGE_MODELS='[{"name": "DALL-E-3", "api_key": "sk-...", "base_url": "..."}, {"name": "DALL-E-2", "api_key": "sk-..."}]'
   
   # 安全配置
   SECRET_KEY=your_secret_key            # 用于JWT签名的密钥
   ACCESS_TOKEN_EXPIRE_MINUTES=60        # 访问令牌过期时间（分钟）
   
   # 存储配置
   UPLOAD_DIR=/app/uploads               # 上传文件存储目录
   MAX_UPLOAD_SIZE=10485760              # 最大上传文件大小（字节）
   ```

4. **数据库初始化**：
   - 数据库结构初始化通过两种方式实现：
     - Alembic迁移脚本：位于 `init_data/migrations/` 目录，用于版本化的数据库结构变更
     - SQL初始化脚本：位于 `init_data/sql/` 目录，用于初始化安装时的基础结构和数据
   - 初始化流程由 `scripts/setup.sh` 脚本管理，根据环境自动选择合适的初始化方式

### 7.4 CI/CD流程

系统采用GitHub Actions进行CI/CD自动化，主要包括以下步骤：

1. **代码检查**: 运行ESLint和Prettier检查代码质量
2. **单元测试**: 运行Jest和Pytest进行单元测试
3. **构建**: 构建Docker镜像
4. **部署**: 根据不同环境部署到不同服务器

部署流程由 `scripts/deploy.sh` 脚本实现，主要步骤包括：

1. 拉取最新代码
2. 根据目标环境加载配置
3. 构建Docker镜像
4. 启动或更新服务
5. 执行数据库迁移
6. 健康检查

## 8. 安全设计

### 8.1 认证与授权

- 使用JWT进行用户认证
- 基于角色的访问控制(RBAC)
- HTTPS加密传输
- 密码加盐哈希存储(bcrypt)

### 8.2 数据安全

- 输入验证和消毒
- 防SQL注入
- CSRF防护
- XSS防护
- 敏感数据加密

## 9. 扩展性设计

### 9.1 水平扩展

- 无状态API设计，支持多实例部署
- 使用Redis进行分布式缓存和会话存储
- 使用消息队列进行任务分发

### 9.2 垂直扩展

- 模块化设计，支持功能扩展
- 插件系统，支持第三方集成
- 多AI模型支持，可切换不同的LLM提供商

## 10. 监控与日志

- 使用Prometheus进行系统监控
- 使用ELK Stack进行日志收集和分析
- 使用Sentry进行错误跟踪
- 定期性能分析和优化

## 11. 总结

AI幻灯片助手采用现代化的前后端分离架构，结合AI技术，为教育工作者提供高效、智能的幻灯片制作工具。系统具有良好的可扩展性和可维护性，能够满足不同用户的需求。 