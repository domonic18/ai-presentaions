# 前端与后端集成评估报告（修订版）

## 1. 项目概述

本报告旨在评估AI幻灯片助手项目的前端应用与后端系统的集成方案，分析技术栈差异、数据库设计对齐、API接口适配以及实施成本。项目基于地区限制，需要移除对外部服务的依赖，采用"彻底改造"方案。

### 1.1 技术栈概览

**前端技术栈**：
- Next.js 14 + React 18 + TypeScript
- 认证：NextAuth.js（需移除）
- 数据库：Prisma ORM + PostgreSQL  
- 状态管理：Zustand
- UI组件：shadcn/ui + Tailwind CSS
- AI集成：Together AI API（需移除）

**后端技术栈**：
- FastAPI + Python
- 数据库：SQLAlchemy ORM + PostgreSQL
- 认证：JWT Token
- AI集成：OpenAI API + 多模型支持
- 任务队列：Celery + Redis
- 向量数据库：Chroma DB

### 1.2 核心改造目标

1. **去除外部服务依赖**：移除NextAuth、Google OAuth、Together AI等
2. **统一数据模型**：前后端数据库设计完全对齐
3. **重构认证系统**：实现基于后端JWT的认证机制
4. **API层重构**：创建统一的API代理层
5. **转为纯客户端应用**：移除Server Actions和服务端渲染

## 2. 前端项目架构分析

### 2.1 目录结构分析

```
frontend/src/
├── app/                    # App Router目录
│   ├── _actions/          # Server Actions（需移除）
│   ├── api/               # API路由（需移除）
│   ├── auth/              # 认证页面（需重构）
│   ├── presentation/      # 演示文稿相关页面
│   └── layout.tsx         # 根布局组件
├── components/            # React组件
│   ├── auth/              # 认证组件（需重构）
│   ├── presentation/      # 演示文稿组件
│   ├── text-editor/       # 文本编辑器
│   └── ui/                # shadcn/ui组件
├── hooks/                 # 自定义Hooks
├── lib/                   # 工具库
├── provider/              # Context提供者
├── server/                # 服务端代码（需移除）
└── states/                # Zustand状态管理
```

### 2.2 核心功能模块

**认证模块**：
- 当前使用NextAuth.js + Google OAuth
- 需要重构为基于后端JWT的认证系统

**演示文稿模块**：
- 创建、编辑、管理演示文稿
- 使用Tiptap富文本编辑器
- 集成AI生成功能

**数据持久化**：
- 当前使用Prisma ORM + Server Actions
- 需要改为RESTful API调用

## 3. 数据库设计对比与统一

### 3.1 用户表设计保持现状

根据用户要求，用户表(users)保留现有的后端数据库设计，不进行修改：

```sql
-- 后端用户表设计（保持不变）
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT true,
    is_superuser BOOLEAN NOT NULL DEFAULT false,
    preferences JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### 3.2 数据模型对比与统一

#### 3.2.1 BaseDocument模型统一

**前端Prisma模型**：
```prisma
model BaseDocument {
    id           String        @id @default(cuid())
    title        String
    type         DocumentType
    userId       String
    user         User          @relation(fields: [userId], references: [id])
    thumbnailUrl String?
    createdAt    DateTime      @default(now())
    updatedAt    DateTime      @updatedAt
    isPublic     Boolean       @default(false)
    documentType String
    presentation Presentation?
    favorites    FavoriteDocument[]
}

enum DocumentType {
    NOTE, DOCUMENT, DRAWING, DESIGN, STICKY_NOTES,
    MIND_MAP, RAG, RESEARCH_PAPER, FLIPBOOK, PRESENTATION
}
```

**后端需要新增的表结构**：
```sql
-- 文档类型枚举
CREATE TYPE document_type AS ENUM (
    'NOTE', 'DOCUMENT', 'DRAWING', 'DESIGN', 'STICKY_NOTES',
    'MIND_MAP', 'RAG', 'RESEARCH_PAPER', 'FLIPBOOK', 'PRESENTATION'
);

-- 基础文档表
CREATE TABLE base_documents (
    id VARCHAR(30) PRIMARY KEY,  -- 使用cuid格式
    title VARCHAR(255) NOT NULL,
    type document_type NOT NULL,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    thumbnail_url TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_public BOOLEAN NOT NULL DEFAULT false,
    document_type VARCHAR(50) NOT NULL
);

CREATE INDEX idx_base_documents_user_id ON base_documents(user_id);
CREATE INDEX idx_base_documents_type ON base_documents(type);
```

#### 3.2.2 Presentation模型统一

**前端Prisma模型**：
```prisma
model Presentation {
    id                String       @id @default(cuid())
    content           Json         // Presentation content including slides, theme, etc.
    theme             String       @default("default")
    imageModel        String?      // The image model used for generating images
    presentationStyle String?      // The style of the presentation
    language          String?      @default("en-US")
    outline           String[]     // Store the presentation outline
    base              BaseDocument @relation(fields: [id], references: [id], onDelete: Cascade)
    templateId        String?
    customThemeId     String?
    customTheme       CustomTheme? @relation(fields: [customThemeId], references: [id])
}
```

**后端需要调整的presentations表**：
```sql
-- 删除现有的presentations表
DROP TABLE IF EXISTS presentations CASCADE;
DROP TABLE IF EXISTS slides CASCADE;

-- 重新创建presentations表，完全向Prisma看齐
CREATE TABLE presentations (
    id VARCHAR(30) PRIMARY KEY REFERENCES base_documents(id) ON DELETE CASCADE,
    content JSONB NOT NULL,                    -- 演示文稿内容，包含幻灯片、主题等
    theme VARCHAR(100) NOT NULL DEFAULT 'default',
    image_model VARCHAR(100),                  -- 用于生成图片的模型
    presentation_style VARCHAR(100),           -- 演示文稿样式
    language VARCHAR(10) DEFAULT 'en-US',     -- 演示文稿语言
    outline TEXT[],                            -- 演示文稿大纲
    template_id VARCHAR(30),                   -- 模板ID
    custom_theme_id VARCHAR(30) REFERENCES custom_themes(id)
);

CREATE INDEX idx_presentations_custom_theme ON presentations(custom_theme_id);
```

#### 3.2.3 CustomTheme模型统一

**前端Prisma模型**：
```prisma
model CustomTheme {
    id            String         @id @default(cuid())
    name          String
    description   String?
    userId        String
    user          User           @relation(fields: [userId], references: [id], onDelete: Cascade)
    logoUrl       String?
    isPublic      Boolean        @default(false)
    createdAt     DateTime       @default(now())
    updatedAt     DateTime       @updatedAt
    themeData     Json           // Store the complete theme configuration
    presentations Presentation[]
}
```

**后端需要新增的custom_themes表**：
```sql
-- 自定义主题表
CREATE TABLE custom_themes (
    id VARCHAR(30) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    logo_url TEXT,
    is_public BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    theme_data JSONB NOT NULL                  -- 完整的主题配置
);

CREATE INDEX idx_custom_themes_user_id ON custom_themes(user_id);
CREATE INDEX idx_custom_themes_public ON custom_themes(is_public);
```

#### 3.2.4 FavoriteDocument模型统一

**前端Prisma模型**：
```prisma
model FavoriteDocument {
    id         String       @id @default(uuid())
    documentId String
    document   BaseDocument @relation(fields: [documentId], references: [id], onDelete: Cascade)
    userId     String
    user       User         @relation(fields: [userId], references: [id])
}
```

**后端需要新增的favorite_documents表**：
```sql
-- 收藏文档表
CREATE TABLE favorite_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id VARCHAR(30) NOT NULL REFERENCES base_documents(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE UNIQUE INDEX idx_favorite_documents_unique ON favorite_documents(document_id, user_id);
CREATE INDEX idx_favorite_documents_user_id ON favorite_documents(user_id);
```

#### 3.2.5 GeneratedImage模型统一

**前端Prisma模型**：
```prisma
model GeneratedImage {
    id        String   @id @default(cuid())
    url       String
    createdAt DateTime @default(now())
    updatedAt DateTime @updatedAt
    userId    String
    user      User     @relation(fields: [userId], references: [id], onDelete: Cascade)
    prompt    String
}
```

**后端需要新增的generated_images表**：
```sql
-- 生成图片表
CREATE TABLE generated_images (
    id VARCHAR(30) PRIMARY KEY,
    url TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    prompt TEXT NOT NULL
);

CREATE INDEX idx_generated_images_user_id ON generated_images(user_id);
CREATE INDEX idx_generated_images_created_at ON generated_images(created_at);
```

### 3.3 数据库迁移脚本

**完整的数据库统一迁移脚本**：
```sql
-- ============================================
-- AI幻灯片助手数据库统一迁移脚本
-- 目标：将后端数据库完全向前端Prisma模型看齐
-- ============================================

BEGIN;

-- 1. 创建文档类型枚举
CREATE TYPE document_type AS ENUM (
    'NOTE', 'DOCUMENT', 'DRAWING', 'DESIGN', 'STICKY_NOTES',
    'MIND_MAP', 'RAG', 'RESEARCH_PAPER', 'FLIPBOOK', 'PRESENTATION'
);

-- 2. 删除现有的presentations表（如果存在）
DROP TABLE IF EXISTS presentations CASCADE;
DROP TABLE IF EXISTS slides CASCADE;
DROP TABLE IF EXISTS themes CASCADE;
DROP TABLE IF EXISTS shared_presentations CASCADE;

-- 3. 创建基础文档表
CREATE TABLE base_documents (
    id VARCHAR(30) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    type document_type NOT NULL,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    thumbnail_url TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_public BOOLEAN NOT NULL DEFAULT false,
    document_type VARCHAR(50) NOT NULL
);

-- 4. 创建自定义主题表
CREATE TABLE custom_themes (
    id VARCHAR(30) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    logo_url TEXT,
    is_public BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    theme_data JSONB NOT NULL
);

-- 5. 创建演示文稿表
CREATE TABLE presentations (
    id VARCHAR(30) PRIMARY KEY REFERENCES base_documents(id) ON DELETE CASCADE,
    content JSONB NOT NULL,
    theme VARCHAR(100) NOT NULL DEFAULT 'default',
    image_model VARCHAR(100),
    presentation_style VARCHAR(100),
    language VARCHAR(10) DEFAULT 'en-US',
    outline TEXT[],
    template_id VARCHAR(30),
    custom_theme_id VARCHAR(30) REFERENCES custom_themes(id)
);

-- 6. 创建收藏文档表
CREATE TABLE favorite_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id VARCHAR(30) NOT NULL REFERENCES base_documents(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 7. 创建生成图片表
CREATE TABLE generated_images (
    id VARCHAR(30) PRIMARY KEY,
    url TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    prompt TEXT NOT NULL
);

-- 8. 创建索引
CREATE INDEX idx_base_documents_user_id ON base_documents(user_id);
CREATE INDEX idx_base_documents_type ON base_documents(type);
CREATE INDEX idx_custom_themes_user_id ON custom_themes(user_id);
CREATE INDEX idx_custom_themes_public ON custom_themes(is_public);
CREATE INDEX idx_presentations_custom_theme ON presentations(custom_theme_id);
CREATE UNIQUE INDEX idx_favorite_documents_unique ON favorite_documents(document_id, user_id);
CREATE INDEX idx_favorite_documents_user_id ON favorite_documents(user_id);
CREATE INDEX idx_generated_images_user_id ON generated_images(user_id);
CREATE INDEX idx_generated_images_created_at ON generated_images(created_at);

-- 9. 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 10. 应用更新时间触发器
CREATE TRIGGER update_base_documents_updated_at 
    BEFORE UPDATE ON base_documents 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_custom_themes_updated_at 
    BEFORE UPDATE ON custom_themes 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_generated_images_updated_at 
    BEFORE UPDATE ON generated_images 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

COMMIT;
```

## 4. 认证系统改造方案

### 4.1 现状分析

**前端当前认证**：
- NextAuth.js + Google OAuth
- Session管理通过NextAuth
- 用户状态存储在服务端Session

**后端当前认证**：
- JWT Token认证
- 基于FastAPI的依赖注入
- 用户验证中间件

### 4.2 统一认证方案

**移除依赖**：
- 移除NextAuth.js和所有OAuth配置
- 移除Google OAuth等外部认证服务

**实现基于后端JWT的认证**：

```typescript
// lib/auth/auth-client.ts
interface LoginCredentials {
  email: string;
  password: string;
}

interface AuthResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    full_name: string;
    is_active: boolean;
    preferences: Record<string, any>;
  };
}

class AuthClient {
  private static instance: AuthClient;
  private apiUrl = process.env.NEXT_PUBLIC_API_URL;

  async login(credentials: LoginCredentials): Promise<AuthResponse> {
    const response = await fetch(`${this.apiUrl}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(credentials),
    });

    if (!response.ok) {
      throw new Error('登录失败');
    }

    const data = await response.json();
    
    // 存储Token到localStorage
    localStorage.setItem('access_token', data.access_token);
    localStorage.setItem('user_data', JSON.stringify(data.user));
    
    return data;
  }

  async logout(): Promise<void> {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user_data');
  }

  getToken(): string | null {
    return localStorage.getItem('access_token');
  }

  isAuthenticated(): boolean {
    return !!this.getToken();
  }
}
```

## 5. API集成改造方案

### 5.1 API适配分析

#### 5.1.1 API架构差异

**前端当前API调用**：
- Server Actions（需移除）
- Prisma直接数据库操作
- 缺乏统一的错误处理

**后端API架构**：
- RESTful API设计
- 标准化的请求/响应格式
- 完整的错误处理机制

#### 5.1.2 API端点映射

**基础文档管理API**：
```typescript
// 前端需求 -> 后端API映射
{
  // 基础文档操作（需新增）
  "获取文档列表": "GET /api/v1/documents",
  "创建基础文档": "POST /api/v1/documents",
  "获取文档详情": "GET /api/v1/documents/{id}",
  "更新文档信息": "PUT /api/v1/documents/{id}",
  "删除文档": "DELETE /api/v1/documents/{id}",
  
  // 演示文稿管理
  "获取演示文稿列表": "GET /api/v1/presentations",
  "创建演示文稿": "POST /api/v1/presentations/generate",
  "获取演示文稿详情": "GET /api/v1/presentations/{id}",
  "更新演示文稿": "PUT /api/v1/presentations/{id}",
  "删除演示文稿": "DELETE /api/v1/presentations/{id}",
  
  // 自定义主题管理（需新增）
  "获取主题列表": "GET /api/v1/themes",
  "创建自定义主题": "POST /api/v1/themes",
  "更新自定义主题": "PUT /api/v1/themes/{id}",
  "删除自定义主题": "DELETE /api/v1/themes/{id}",
  
  // 收藏管理（需新增）
  "添加收藏": "POST /api/v1/documents/{id}/favorite",
  "移除收藏": "DELETE /api/v1/documents/{id}/favorite",
  "获取收藏列表": "GET /api/v1/documents/favorites",
  
  // 图片生成管理（需新增）
  "获取生成图片列表": "GET /api/v1/images",
  "删除生成图片": "DELETE /api/v1/images/{id}"
}
```

**缺失接口开发估算**：
- 基础文档CRUD接口：5个接口，估算8工时
- 自定义主题CRUD接口：4个接口，估算6工时  
- 收藏功能接口：3个接口，估算4工时
- 图片管理接口：2个接口，估算3工时
- 演示文稿更新接口：1个接口，估算2工时
- **总计：15个接口，23工时**

#### 5.1.3 API代理层设计

创建统一的API客户端，处理所有前后端通信：

```typescript
// lib/api/api-client.ts
interface ApiResponse<T> {
  data: T;
  message?: string;
  status: 'success' | 'error';
}

class ApiClient {
  private baseUrl: string;
  private authClient: AuthClient;

  constructor() {
    this.baseUrl = process.env.NEXT_PUBLIC_API_URL!;
    this.authClient = AuthClient.getInstance();
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const token = this.authClient.getToken();
    
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
        ...options.headers,
      },
      ...options,
    });

    if (response.status === 401) {
      this.authClient.logout();
      window.location.href = '/auth/login';
      throw new Error('认证失效，请重新登录');
    }

    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.detail || '请求失败');
    }

    return data;
  }

  // 基础文档管理
  async getDocuments(params?: GetDocumentsParams) {
    const query = new URLSearchParams(params as any).toString();
    return this.request<BaseDocument[]>(`/api/v1/documents?${query}`);
  }

  async createDocument(data: CreateDocumentRequest) {
    return this.request<BaseDocument>('/api/v1/documents', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  // 演示文稿管理
  async getPresentations() {
    return this.request<Presentation[]>('/api/v1/presentations');
  }

  async createPresentation(data: CreatePresentationRequest) {
    return this.request<Presentation>('/api/v1/presentations/generate', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }

  async updatePresentation(id: string, data: UpdatePresentationRequest) {
    return this.request<Presentation>(`/api/v1/presentations/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // 自定义主题管理
  async getThemes() {
    return this.request<CustomTheme[]>('/api/v1/themes');
  }

  async createTheme(data: CreateThemeRequest) {
    return this.request<CustomTheme>('/api/v1/themes', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  }
}
```

### 5.2 流式数据处理

#### 5.2.1 当前流式处理分析

**前端现状**：
- 使用LangChain库处理流式输出
- 基于Together AI的SSE响应
- 事件格式：`data: {"content": "...", "type": "content"}`

**后端现状**：
- 使用FastAPI的StreamingResponse
- 自定义SSE事件格式
- 支持多种事件类型：progress、slide、complete、error

#### 5.2.2 标准化SSE事件设计

**统一的SSE事件格式**：
```typescript
// 标准化的SSE事件类型
interface SSEEvent {
  id: string;                    // 事件唯一标识
  type: SSEEventType;           // 事件类型
  data: any;                    // 事件数据
  timestamp: number;            // 时间戳
  session_id?: string;          // 会话标识
}

enum SSEEventType {
  GENERATION_START = 'generation_start',     // 生成开始
  PROGRESS_UPDATE = 'progress_update',       // 进度更新
  OUTLINE_GENERATED = 'outline_generated',   // 大纲生成完成
  SLIDE_GENERATED = 'slide_generated',       // 单页幻灯片生成完成
  IMAGE_GENERATING = 'image_generating',     // 图片生成中
  IMAGE_GENERATED = 'image_generated',       // 图片生成完成
  GENERATION_COMPLETE = 'generation_complete', // 全部生成完成
  GENERATION_ERROR = 'generation_error',     // 生成错误
  KEEP_ALIVE = 'keep_alive'                  // 心跳保持连接
}
```

**前端EventSource客户端实现**：
```typescript
// lib/api/sse-client.ts
interface GenerationProgress {
  current_step: number;
  total_steps: number;
  step_name: string;
  percentage: number;
}

class SSEClient {
  private eventSource: EventSource | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 3;

  async startGeneration(
    presentationId: string,
    onProgress: (progress: GenerationProgress) => void,
    onSlideGenerated: (slide: any) => void,
    onComplete: (presentation: any) => void,
    onError: (error: string) => void
  ) {
    const token = AuthClient.getInstance().getToken();
    const url = `${process.env.NEXT_PUBLIC_API_URL}/api/v1/presentations/${presentationId}/generate/stream`;
    
    this.eventSource = new EventSource(`${url}?token=${token}`);

    this.eventSource.onopen = () => {
      console.log('SSE连接已建立');
      this.reconnectAttempts = 0;
    };

    this.eventSource.onmessage = (event) => {
      try {
        const sseEvent: SSEEvent = JSON.parse(event.data);
        
        switch (sseEvent.type) {
          case SSEEventType.PROGRESS_UPDATE:
            onProgress(sseEvent.data);
            break;
            
          case SSEEventType.SLIDE_GENERATED:
            onSlideGenerated(sseEvent.data);
            break;
            
          case SSEEventType.GENERATION_COMPLETE:
            onComplete(sseEvent.data);
            this.close();
            break;
            
          case SSEEventType.GENERATION_ERROR:
            onError(sseEvent.data.message);
            this.close();
            break;
            
          case SSEEventType.KEEP_ALIVE:
            // 心跳事件，保持连接
            break;
        }
      } catch (error) {
        console.error('SSE事件解析失败:', error);
      }
    };

    this.eventSource.onerror = (error) => {
      console.error('SSE连接错误:', error);
      
      if (this.reconnectAttempts < this.maxReconnectAttempts) {
        this.reconnectAttempts++;
        setTimeout(() => {
          this.startGeneration(presentationId, onProgress, onSlideGenerated, onComplete, onError);
        }, 1000 * this.reconnectAttempts);
      } else {
        onError('连接失败，请刷新页面重试');
      }
    };
  }

  close() {
    if (this.eventSource) {
      this.eventSource.close();
      this.eventSource = null;
    }
  }
}
```

**后端SSE格式标准化改造**：
```python
# services/ai/generation_service.py
async def generate_presentation_stream(
    self,
    presentation_id: str,
    user_id: str
) -> AsyncGenerator[str, None]:
    """流式生成演示文稿内容"""
    
    session_id = str(uuid.uuid4())
    
    try:
        # 发送开始事件
        yield self._format_sse_event(
            event_type=SSEEventType.GENERATION_START,
            data={"presentation_id": presentation_id, "session_id": session_id}
        )
        
        # 生成大纲
        yield self._format_sse_event(
            event_type=SSEEventType.PROGRESS_UPDATE,
            data={
                "current_step": 1,
                "total_steps": 5,
                "step_name": "生成演示文稿大纲",
                "percentage": 20
            }
        )
        
        outline = await self._generate_outline(prompt)
        yield self._format_sse_event(
            event_type=SSEEventType.OUTLINE_GENERATED,
            data={"outline": outline}
        )
        
        # 逐页生成幻灯片
        for i, slide_data in enumerate(slides_data):
            yield self._format_sse_event(
                event_type=SSEEventType.PROGRESS_UPDATE,
                data={
                    "current_step": i + 2,
                    "total_steps": len(slides_data) + 1,
                    "step_name": f"生成第{i+1}页幻灯片",
                    "percentage": int((i + 2) / (len(slides_data) + 1) * 100)
                }
            )
            
            slide = await self._generate_slide(slide_data)
            yield self._format_sse_event(
                event_type=SSEEventType.SLIDE_GENERATED,
                data={"slide": slide, "index": i}
            )
        
        # 生成完成
        presentation = await self._finalize_presentation(presentation_id)
        yield self._format_sse_event(
            event_type=SSEEventType.GENERATION_COMPLETE,
            data={"presentation": presentation}
        )
        
    except Exception as e:
        yield self._format_sse_event(
            event_type=SSEEventType.GENERATION_ERROR,
            data={"message": str(e), "session_id": session_id}
        )

def _format_sse_event(self, event_type: SSEEventType, data: Dict[str, Any]) -> str:
    """格式化SSE事件"""
    event = {
        "id": str(uuid.uuid4()),
        "type": event_type.value,
        "data": data,
        "timestamp": int(time.time() * 1000)
    }
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
```

## 6. 前端组件重构方案

### 6.1 认证组件重构

**移除NextAuth依赖**：
```typescript
// components/auth/login-form.tsx - 重构后
'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { AuthClient } from '@/lib/auth/auth-client';

export function LoginForm() {
  const [credentials, setCredentials] = useState({ email: '', password: '' });
  const [loading, setLoading] = useState(false);
  const router = useRouter();
  const authClient = AuthClient.getInstance();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      await authClient.login(credentials);
      router.push('/dashboard');
    } catch (error) {
      console.error('登录失败:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        type="email"
        placeholder="邮箱地址"
        value={credentials.email}
        onChange={(e) => setCredentials(prev => ({ 
          ...prev, email: e.target.value 
        }))}
        className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
        required
      />
      <Input
        type="password"
        placeholder="密码"
        value={credentials.password}
        onChange={(e) => setCredentials(prev => ({ 
          ...prev, password: e.target.value 
        }))}
        className="block w-full rounded-md border transition-all duration-200 text-gray-900 bg-white placeholder-gray-400 border-gray-300 shadow-sm focus:border-blue-500 focus:ring-2 focus:ring-blue-500 focus:ring-opacity-20 focus:outline-none hover:border-gray-400"
        required
      />
      <Button 
        type="submit" 
        disabled={loading}
        className="w-full bg-blue-600 text-white border-blue-600 hover:bg-blue-700 hover:border-blue-700 hover:shadow-md focus:ring-blue-500 active:bg-blue-800"
      >
        {loading ? '登录中...' : '登录'}
      </Button>
    </form>
  );
}
```

### 6.2 数据获取Hook重构

```typescript
// hooks/use-presentations.ts
import { useState, useEffect } from 'react';
import { ApiClient } from '@/lib/api/api-client';

export function usePresentations() {
  const [presentations, setPresentations] = useState<Presentation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  const apiClient = new ApiClient();

  useEffect(() => {
    loadPresentations();
  }, []);

  const loadPresentations = async () => {
    try {
      setLoading(true);
      const response = await apiClient.getPresentations();
      setPresentations(response.data);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  };

  const createPresentation = async (data: CreatePresentationRequest) => {
    try {
      const response = await apiClient.createPresentation(data);
      setPresentations(prev => [response.data, ...prev]);
      return response.data;
    } catch (err) {
      setError(err instanceof Error ? err.message : '创建失败');
      throw err;
    }
  };

  return {
    presentations,
    loading,
    error,
    loadPresentations,
    createPresentation,
  };
}
```

### 6.3 状态管理重构

```typescript
// states/auth-store.ts
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface User {
  id: string;
  email: string;
  full_name: string;
  is_active: boolean;
  preferences: Record<string, any>;
}

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  login: (user: User) => void;
  logout: () => void;
  updateUser: (updates: Partial<User>) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,

      login: (user) => set({ user, isAuthenticated: true }),
      
      logout: () => set({ user: null, isAuthenticated: false }),
      
      updateUser: (updates) => set((state) => ({
        user: state.user ? { ...state.user, ...updates } : null,
      })),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    }
  )
);
```

## 7. 数据库与API整合建议

### 7.1 数据模型统一策略

基于前端Prisma模型和后端现有架构，建议采用以下统一策略：

1. **保持users表现状**：维持现有的后端users表设计
2. **新增前端特有表**：完全按照Prisma模式创建BaseDocument、CustomTheme等表
3. **重构presentations表**：向Prisma模型看齐，去除后端特有的slides分离设计
4. **统一主键策略**：新建表使用cuid，保持与前端一致

### 7.2 API接口完善计划

**第一阶段：基础文档管理（8工时）**
- 实现BaseDocument的CRUD操作
- 支持文档类型枚举和筛选
- 实现收藏功能接口

**第二阶段：主题管理（6工时）**
- 实现CustomTheme的CRUD操作
- 支持主题公开/私有设置
- 主题与演示文稿的关联管理

**第三阶段：图片管理（3工时）**
- 实现GeneratedImage的管理接口
- 图片存储和访问优化

**第四阶段：演示文稿增强（2工时）**
- 增强演示文稿更新接口
- 支持Prisma模型的所有字段

### 7.3 数据迁移注意事项

1. **备份现有数据**：迁移前完整备份presentations相关数据
2. **数据格式转换**：现有slides内容需要合并到presentations.content中
3. **主键映射**：UUID到cuid的转换和映射关系维护
4. **外键约束**：确保所有外键关系正确建立

## 8. 彻底改造实施计划

### 8.1 改造任务分解

**阶段一：基础架构调整（6工时）**
- 移除NextAuth和外部服务依赖：2工时
- 创建API客户端基础架构：2工时
- 重构认证系统基础组件：2工时

**阶段二：数据库统一（8工时）**
- 执行数据库迁移脚本：2工时
- 后端数据模型调整：4工时
- API接口适配测试：2工时

**阶段三：API接口开发（23工时）**
- 基础文档CRUD接口：8工时
- 自定义主题CRUD接口：6工时
- 收藏功能接口：4工时
- 图片管理接口：3工时
- 演示文稿更新接口：2工时

**阶段四：流式处理优化（10工时）**
- 后端SSE事件格式标准化：4工时
- 前端EventSource客户端重构：3工时
- 错误处理和重连机制：2工时
- 流式生成组件优化：1工时

**阶段五：前端重构（15工时）**
- 认证相关组件重构：4工时
- 数据获取Hook重构：4工时
- 状态管理系统调整：3工时
- 演示文稿相关组件适配：4工时

**阶段六：集成测试和优化（8工时）**
- 端到端功能测试：4工时
- 性能优化和Bug修复：3工时
- 文档更新：1工时

### 8.2 总工期估算

- **总开发工时：70工时**
- **按每天8工时计算：约9个工作日**
- **考虑测试和调试：总工期约2周**

### 8.3 人力资源需求

- **后端开发：1人，负责数据库迁移、API开发、SSE优化**
- **前端开发：1人，负责组件重构、API集成、状态管理**
- **测试验证：0.5人，负责集成测试和问题验证**

### 8.4 风险评估

**高风险项**：
- 数据库迁移过程中的数据一致性
- SSE流式处理的稳定性
- 用户认证状态的平滑迁移

**缓解措施**：
- 在测试环境充分验证迁移脚本
- 实现完善的错误处理和重连机制
- 提供登录状态迁移的用户指导

## 9. 总结与建议

### 9.1 改造方案总结

本次前后端集成评估确定了"彻底改造"方案，主要改造内容包括：

1. **完全移除外部服务依赖**：去除NextAuth、Google OAuth、Together AI等外部服务
2. **数据库设计完全统一**：后端数据库向前端Prisma模型看齐，保持users表不变
3. **API层完全重构**：创建统一的API代理层，移除Server Actions
4. **认证系统基于后端JWT**：实现纯客户端认证机制
5. **流式处理标准化**：统一SSE事件格式，提升用户体验

### 9.2 技术优势

- **完全自主可控**：移除所有外部服务依赖
- **架构清晰统一**：前后端数据模型完全一致
- **性能优化**：标准化的流式处理提升响应速度
- **维护性强**：统一的API层便于后期维护

### 9.3 实施建议

1. **分阶段实施**：按照6个阶段逐步推进，降低风险
2. **充分测试**：每个阶段完成后进行充分的测试验证  
3. **数据备份**：在数据库迁移前务必进行完整备份
4. **用户通知**：提前通知用户可能的服务中断和迁移事项

### 9.4 预期效果

改造完成后，项目将实现：
- 完全自主可控的技术栈
- 统一规范的前后端架构
- 优化的用户体验和性能表现
- 便于维护和扩展的代码结构

**本改造方案预计总工期2周，能够有效解决当前技术架构中的依赖问题，为项目的长期稳定发展奠定坚实基础。** 