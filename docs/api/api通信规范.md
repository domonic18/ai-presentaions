# AI幻灯片助手 API 文档

## 概述

AI幻灯片助手提供RESTful API接口，支持用户认证、幻灯片管理、AI生成等功能。API采用JSON格式进行数据交换，支持流式输出。

**主要功能模块**:
- **认证模块** (`/auth`): 用户注册、登录、认证
- **用户管理** (`/users`): 用户信息管理
- **演示文稿管理** (`/presentations`): 基础CRUD操作
- **AI生成** (`/generate`): AI自动生成幻灯片
- **文件管理** (`/files`): 文件上传和管理
- **AI模型** (`/models`): 可用模型查询
- **图标服务** (`/icons`): 图标搜索和管理
- **主题管理** (`/themes`): 主题配置和管理

**Base URL**: `http://localhost:8000/api/v1` (开发环境)

**认证方式**: Bearer Token (JWT)

**API版本管理**:
- 当前版本: v1
- 支持的版本: v1
- 弃用通知: 当接口即将弃用时，响应头将包含 `Deprecation: true; sunset="YYYY-MM-DD"`
- 版本兼容: 向后兼容至少12个月

## 认证相关接口

### 用户注册
```http
POST /auth/register
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "securepassword123",
  "full_name": "张三"
}
```

**说明**: 
- 密码长度至少8个字符
- 邮箱格式会自动转换为小写
- 返回状态码: 201

**响应**:
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "张三",
  "is_active": true,
  "is_superuser": false,
  "preferences": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 用户登录
```http
POST /auth/login
```

**请求格式**: `application/x-www-form-urlencoded` (OAuth2标准)

**请求体**:
```
username=user@example.com&password=securepassword123
```

**说明**: 
- 使用OAuth2PasswordRequestForm标准格式
- `username`字段实际接收邮箱地址
- 支持标准OAuth2客户端库

**响应**:
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

### 获取当前用户信息
```http
GET /users/me
```

**响应**:
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "张三",
  "is_active": true,
  "is_superuser": false,
  "preferences": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 更新当前用户信息
```http
PUT /users/me
```

**请求体**:
```json
{
  "full_name": "新姓名",
  "preferences": {"theme": "dark"}
}
```

**响应**: 返回更新后的用户信息

## 幻灯片管理接口

### 获取演示文稿列表
```http
GET /presentations
```

**查询参数**:
- `page`: 页码 (默认: 1, 最小: 1)
- `limit`: 每页数量 (默认: 10, 范围: 1-100)
- `search`: 搜索关键词 (可选)

**响应**:
```json
{
  "data": [
    {
      "id": "uuid",
      "title": "幻灯片标题",
      "description": "幻灯片描述",
      "theme_id": "default",
      "user_id": "uuid",
      "slide_count": 10,
      "is_public": false,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 50,
    "total_pages": 5
  }
}
```

### 创建演示文稿
```http
POST /presentations
```

**请求体**:
```json
{
  "title": "新的演示文稿",
  "description": "演示文稿描述",
  "theme_id": "default"
}
```

**响应** (状态码: 201):
```json
{
  "id": "uuid",
  "title": "新的演示文稿",
  "description": "演示文稿描述",
  "theme_id": "default",
  "user_id": "uuid",
  "slide_count": 0,
  "is_public": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 获取演示文稿详情
```http
GET /presentations/{presentation_id}
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**响应**:
```json
{
  "presentation": {
    "id": "uuid",
    "title": "幻灯片标题",
    "description": "幻灯片描述",
    "theme_settings": {
      "name": "default",
      "colors": {
        "primary": "#4339e6",
        "secondary": "#f5f7fb"
      }
    },
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  },
  "slides": [
    {
      "id": "uuid",
      "slide_index": 0,
      "layout_type": 1,
      "content": {
        "title": "幻灯片标题",
        "text": "幻灯片内容",
        "items": ["项目1", "项目2"]
      },
      "styles": {}
    }
  ]
}
```

### 更新演示文稿
```http
PUT /presentations/{presentation_id}
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**请求体**:
```json
{
  "title": "更新的标题",
  "description": "更新的描述",
  "theme_id": "business"
}
```

**响应**: 返回更新后的演示文稿详情（同获取详情接口格式）

### 删除演示文稿
```http
DELETE /presentations/{presentation_id}
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**响应**: 状态码 204 (无内容)

## 幻灯片编辑接口

### 创建幻灯片
```http
POST /presentations/{presentation_id}/slides
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**请求体**:
```json
{
  "slide_index": 0,
  "layout_type": 1,
  "content": {
    "title": "幻灯片标题",
    "body": "幻灯片内容"
  },
  "styles": {}
}
```

**响应** (状态码: 201):
```json
{
  "id": "uuid",
  "slide_index": 0,
  "layout_type": 1,
  "content": {
    "title": "幻灯片标题",
    "body": "幻灯片内容"
  },
  "styles": {},
  "presentation_id": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 获取单个幻灯片
```http
GET /slides/{slide_id}
```

**路径参数**:
- `slide_id`: 幻灯片ID

**响应**: 返回幻灯片详情（同创建响应格式）

### 更新幻灯片
```http
PUT /slides/{slide_id}
```

**路径参数**:
- `slide_id`: 幻灯片ID

**请求体**:
```json
{
  "layout_type": 2,
  "content": {
    "title": "更新的标题",
    "body": "更新的内容"
  },
  "styles": {
    "background": "#ffffff"
  }
}
```

**响应**: 返回更新后的幻灯片详情

### 删除幻灯片
```http
DELETE /slides/{slide_id}
```

**路径参数**:
- `slide_id`: 幻灯片ID

**响应**: 状态码 204 (无内容)

### 更新演示文稿封面
```http
POST /presentations/{presentation_id}/thumbnail
```
**说明**: 更新指定演示文稿的封面缩略图。请求体为二进制图片文件。

**路径参数**:
- `presentation_id`: 演示文稿ID。

**请求格式**: `image/png` 或 `image/jpeg`

**响应**:
```json
{
  "file_id": "uuid",
  "file_url": "https://example.com/thumbnails/new_thumbnail.jpg"
}
```

### 修改演示文稿主题
```http
PUT /presentations/{presentation_id}/theme
```
**说明**: 修改指定演示文稿的主题配置。

**路径参数**:
- `presentation_id`: 演示文稿ID。

**请求体**:
```json
{
  "theme_id": "dark_mode_v2",
  "custom_settings": {
    "colors": {
      "primary": "#000000",
      "secondary": "#FFFFFF"
    },
    "font": "HarmonyOS Sans"
  }
}
```
**响应**: 204 No Content

### 批量更新幻灯片
```http
PUT /presentations/{presentation_id}/slides
```
**说明**: 批量更新演示文稿中的幻灯片，主要用于拖拽排序、批量删除等场景。

**路径参数**:
- `presentation_id`: 演示文稿ID。

**请求体** (幻灯片对象数组):
```json
[
  { "id": "slide_uuid_1", "slide_index": 0 },
  { "id": "slide_uuid_3", "slide_index": 1 },
  { "id": "slide_uuid_2", "slide_index": 2 }
]
```
**响应**: 204 No Content

### 导出为PPTX
```http
GET /presentations/{presentation_id}/export/pptx
```
**说明**: 将指定的演示文稿导出为 `.pptx` 格式的文件。

**路径参数**:
- `presentation_id`: 演示文稿ID。

**响应**: 二进制文件流 (`application/vnd.openxmlformats-officedocument.presentationml.presentation`)

## AI模型配置接口

### 获取可用AI模型
```http
GET /models
```

**查询参数**:
- `type`: 模型类型 (text, image, embedding)，可选

**响应**:

当指定模型类型时:
```json
{
  "models": [
    {
      "name": "qwen-max",
      "type": "text",
      "provider": "Alibaba",
      "capabilities": ["generation", "analysis"],
      "max_tokens": 8000,
      "is_available": true
    }
  ],
  "type": "text"
}
```

当不指定类型时:
```json
{
  "text_models": [
    {
      "name": "qwen-max",
      "type": "text",
      "provider": "Alibaba",
      "capabilities": ["generation", "analysis"], 
      "max_tokens": 8000,
      "is_available": true
    }
  ],
  "image_models": [
    {
      "name": "DALL-E-3",
      "type": "image", 
      "provider": "OpenAI",
      "supported_sizes": ["1024x1024", "1792x1024"],
      "is_available": true
    }
  ],
  "embedding_models": [
    {
      "name": "text-embedding-ada-002",
      "type": "embedding",
      "provider": "OpenAI",
      "dimensions": 1536,
      "is_available": true
    }
  ],
  "defaults": {
    "text_model": "qwen-max",
    "image_model": "DALL-E-3",
    "embedding_model": "text-embedding-ada-002"
  }
}
```

### 获取默认模型配置
```http
GET /models/defaults
```

**响应**:
```json
{
  "defaults": {
    "text_model": "qwen-max",
    "image_model": "DALL-E-3", 
    "embedding_model": "text-embedding-ada-002"
  }
}
```

## AI生成接口

### 创建生成数据任务
```http
POST /generate/data
```

**说明**: 创建演示文稿并启动后台生成任务 - 参考Presenton的POST /ppt/generate/data

**请求体**:
```json
{
  "title": "AI在教育领域的应用与前景",
  "input_content": "本次演示将深入探讨人工智能技术在现代教育中的革命性应用。我们将分析AI如何通过个性化学习、智能评估、虚拟助教等方式重塑传统教育模式，提升学习效果和教学质量。同时展望AI教育的未来发展趋势，包括技术挑战、伦理考量以及政策建议。",
  "slide_count": 8,
  "theme": "professional",
  "language": "zh-CN",
  "tone": "educational",
  "ai_model_name": "qwen-max",
  "outline": [
    {
      "slide_index": 0,
      "title": "AI教育概述",
      "points": ["人工智能基础", "教育应用现状"],
      "slide_type": 1,
      "needs_image": true
    }
  ],
  "generation_options": {
    "include_images": true,
    "include_charts": false
  }
}
```

**参数约束**:
- `title`: 字符串，必填，最长 200 字符，最少 1 字符
- `input_content`: 字符串，必填，最长 50000 字符，最少 1 字符
- `slide_count`: 整数，可选，范围 3-20，默认 8
- `theme`: 字符串，可选，默认 "default"
- `language`: 枚举值，可选，["zh-CN", "en-US", "ja-JP"]，默认 "zh-CN"
- `tone`: 字符串，可选，语调风格
- `ai_model_name`: 字符串，可选，指定AI模型
- `outline`: 数组，可选，如果提供则使用，否则后端生成
- `generation_options`: 对象，可选，生成选项配置

**响应**:
```json
{
  "presentation_id": "uuid",
  "session_token": "",
  "status": "created"
}
```

**⚠️ 重要变更**: 
- 新架构不再使用 `session_token`，该字段为空字符串
- 移除了 `description` 字段，所有描述性内容应包含在 `input_content` 中
- 支持预定义大纲或自动生成大纲

### 流式生成接口 (SSE)
```http
GET /generate/stream
```

**说明**: 流式生成接口 - 参考Presenton的GET /ppt/generate/stream

**查询参数**:
- `presentation_id`: 演示文稿ID，必填
- `ai_model_name`: 指定使用的AI模型名称，可选
- `access_token`: 访问令牌，可选（如果无法通过Header传递认证）

**请求头**:
```
Authorization: Bearer <token>
```

**响应头**:
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
Access-Control-Allow-Origin: *
```

### 生成大纲接口
```http
POST /generate/outline
```

**说明**: 独立的大纲生成接口，用于预览生成效果

**请求体**:
```json
{
  "title": "AI在教育领域的应用",
  "input_content": "关于AI教育应用的详细描述",
  "slide_count": 8,
  "theme": "professional",
  "language": "zh-CN",
  "ai_model_name": "qwen-max"
}
```

**响应**:
```json
{
  "outline": [
    {
      "slide_index": 0,
      "title": "AI教育概述",
      "points": ["人工智能基础", "教育应用现状"],
      "slide_type": 1,
      "needs_image": true
    },
    {
      "slide_index": 1,
      "title": "个性化学习",
      "points": ["学习路径定制", "智能推荐系统"],
      "slide_type": 2,
      "needs_image": false
    }
  ],
  "slide_count": 8,
  "status": "success"
}
```

### 生成标题接口
```http
POST /generate/title
```

**说明**: 为现有演示文稿生成标题和子标题

**请求体**:
```json
{
  "presentation_id": "uuid",
  "ai_model_name": "qwen-max"
}
```

**响应**:
```json
{
  "presentation_id": "uuid",
  "title": "AI驱动的未来教育变革",
  "slide_titles": [
    "AI教育概述",
    "个性化学习革命",
    "智能评估系统",
    "虚拟助教技术",
    "挑战与机遇",
    "发展趋势展望"
  ],
  "status": "completed"
}
```

### 生成图片接口
```http
POST /generate/image
```

**说明**: 独立的图片生成接口

**请求体**:
```json
{
  "prompt": "modern classroom with AI technology integration",
  "ai_model_name": "DALL-E-3",
  "quality": "standard",
  "size": "1024x1024",
  "theme_prompt": "professional educational presentation style"
}
```

**响应**:
```json
{
  "image_url": "https://example.com/generated/image.jpg",
  "status": "success"
}
```

## SSE流式生成事件规范

### 事件类型定义
流式生成接口使用Server-Sent Events (SSE) 协议，支持以下事件类型：

| 事件类型 | 说明 | 必需字段 | 可选字段 |
|---------|------|----------|----------|
| `status` | 状态更新消息 | `type`, `status` | - |
| `slide_start` | 幻灯片开始生成 | `type`, `slide_index`, `layout_type` | - |
| `slide_content` | 幻灯片内容数据 | `type`, `slide_index`, `content` | - |
| `slide_complete` | 幻灯片生成完成 | `type`, `slide_index` | - |
| `complete` | 全部生成完成 | `type` | `message` |
| `error` | 错误消息 | `type`, `error` | - |

### 具体事件格式

#### 1. 状态更新消息 (`status`)
```json
{
  "type": "status",
  "status": "正在生成大纲..."
}
```

#### 2. 幻灯片开始生成 (`slide_start`)
```json
{
  "type": "slide_start",
  "slide_index": 0,
  "layout_type": 1
}
```

#### 3. 幻灯片内容数据 (`slide_content`)
```json
{
  "type": "slide_content",
  "slide_index": 0,
  "content": {
    "title": "AI教育概述",
    "body": "人工智能正在革命性地改变传统教育模式...",
    "image_prompts": ["modern AI classroom technology"]
  }
}
```

#### 4. 幻灯片生成完成 (`slide_complete`)
```json
{
  "type": "slide_complete",
  "slide_index": 0
}
```

#### 5. 全部生成完成 (`complete`)
```json
{
  "type": "complete",
  "message": "所有幻灯片生成完成"
}
```

#### 6. 错误消息 (`error`)
```json
{
  "type": "error",
  "error": "生成过程中出现错误，请重试"
}
```

### 标准生成流程
1. `status` → "开始准备生成内容..."
2. `status` → "正在生成大纲..."
3. 对每张幻灯片：
   - `slide_start` → 开始生成指定幻灯片
   - `slide_content` → 幻灯片内容数据
   - `slide_complete` → 幻灯片生成完成
4. `complete` → 全部生成完成

## 幻灯片管理接口（基础CRUD）

### 创建演示文稿
```http
POST /presentations
```

**请求体**:
```json
{
  "title": "演示文稿标题",
  "description": "演示文稿描述",
  "theme_id": "default"
}
```

**响应**: 201 Created
```json
{
  "id": "uuid",
  "title": "演示文稿标题",
  "description": "演示文稿描述",
  "theme_id": "default",
  "user_id": "uuid",
  "slide_count": 0,
  "is_public": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 更新演示文稿
```http
PUT /presentations/{presentation_id}
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**请求体**:
```json
{
  "title": "更新后的标题",
  "description": "更新后的描述",
  "theme_id": "business"
}
```

**响应**: 返回完整的演示文稿详情

### 删除演示文稿
```http
DELETE /presentations/{presentation_id}
```

**路径参数**:
- `presentation_id`: 演示文稿ID

**响应**: 204 No Content

## 幻灯片编辑接口

### 更新幻灯片内容
```http
PUT /presentations/{presentation_id}/slides/{slide_id}
```

### 添加新幻灯片
```http
POST /presentations/{presentation_id}/slides
```

### 删除幻灯片
```http
DELETE /presentations/{presentation_id}/slides/{slide_id}
```

## 图片和文件接口

### 上传文件
```http
POST /files/upload
```

**请求**: multipart/form-data
- `file`: 上传的文件

**参数约束**:
- 图片文件: 最大 10MB，支持类型 ["jpg", "jpeg", "png", "webp", "gif"]
- 文档文件: 最大 50MB，支持类型 ["pdf", "docx", "txt"]

**响应**:
```json
{
  "file_id": "uuid",
  "file_url": "http://localhost:8000/uploads/file.jpg",
  "file_name": "original_name.jpg",
  "file_size": 1024000,
  "mime_type": "image/jpeg",
  "scan_status": "clean",
  "upload_timestamp": "2024-01-01T00:00:00Z"
}
```

### 生成图片
```http
POST /images/generate
```

**请求体**:
```json
{
  "prompt": "一个现代化的办公室",
  "style": "realistic",
  "size": "1024x1024",
  "model": "DALL-E-3"
}
```

**响应**:
```json
{
  "image_id": "uuid",
  "image_url": "https://example.com/generated/image.jpg",
  "prompt": "一个现代化的办公室",
  "generation_time": 15.5
}
```

## 图标管理接口

### 搜索图标
```http
POST /icons/search
```

**请求体**:
```json
{
  "queries": ["文档", "报告", "数据分析"],
  "limit": 5,
  "categories": ["office", "business"]
}
```

**参数说明**:
- `queries`: 图标搜索关键词列表，支持自然语言描述
- `limit`: 每个查询返回的最大结果数 (默认: 5)
- `categories`: 限制搜索的图标分类 (可选)

**响应**:
```json
{
  "icons": [
    {
      "path": "/assets/icons/document.svg",
      "name": "document",
      "category": "office",
      "similarity_score": 0.92,
      "keywords": ["文档", "文件", "纸张", "报告"]
    },
    {
      "path": "/assets/icons/chart.svg",
      "name": "chart",
      "category": "business",
      "similarity_score": 0.85,
      "keywords": ["图表", "数据", "分析", "统计"]
    }
  ]
}
```

### 获取图标分类
```http
GET /icons/categories
```

**响应**:
```json
{
  "categories": [
    "office",
    "business",
    "education",
    "technology",
    "healthcare",
    "social"
  ]
}
```

### 获取图标预览
```http
GET /icons/preview/{icon_path}
```

**参数说明**:
- `icon_path`: 图标路径，URL编码

**查询参数**:
- `color`: 图标颜色 (十六进制，默认: 原始颜色)
- `size`: 图标大小 (像素，默认: 64)

**响应**: 
图标文件 (SVG/PNG)

## 主题管理接口

### 获取可用主题
```http
GET /themes
```

**响应**:
```json
{
  "themes": [
    {
      "id": "default",
      "name": "默认主题",
      "description": "简洁大方的默认主题",
      "preview_url": "/themes/default/preview.jpg",
      "color_scheme": {
        "primary": "#3B82F6",
        "secondary": "#64748B"
      },
      "is_system": true
    },
    {
      "id": "business",
      "name": "商务主题",
      "description": "专业商务风格主题",
      "preview_url": "/themes/business/preview.jpg",
      "color_scheme": {
        "primary": "#1E40AF",
        "secondary": "#475569"
      },
      "is_system": true
    }
  ]
}
```

### 获取主题详情
```http
GET /themes/{theme_id}
```

**路径参数**:
- `theme_id`: 主题ID

**响应**: 返回单个主题的详细信息

### 应用主题
```http
POST /presentations/{presentation_id}/theme
```

**请求体**:
```json
{
  "theme_id": "uuid",
  "scope": "global",
  "target_slides": [1, 3, 5],
  "custom_colors": {
    "primary": "#ff6b6b",
    "secondary": "#4ecdc4"
  },
  "override_elements": ["title", "content"]
}
```

**参数说明**:
- `scope`: 应用范围 ["global", "slides", "elements"]
- `target_slides`: 当scope为"slides"时指定目标幻灯片索引
- `override_elements`: 当scope为"elements"时指定要覆盖的元素类型

## 导出接口

### 创建导出任务
```http
POST /presentations/{presentation_id}/exports
```

**请求体**:
```json
{
  "format": "pptx",
  "quality": "high",
  "include_animations": true,
  "watermark": false
}
```

**响应**:
```json
{
  "task_id": "uuid",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "estimated_completion": "2024-01-01T00:02:00Z"
}
```

### 查询导出进度
```http
GET /exports/{task_id}
```

**响应**:
```json
{
  "task_id": "uuid",
  "status": "completed",
  "progress": 100,
  "download_url": "https://example.com/exports/presentation.pptx",
  "file_size": 2048000,
  "expires_at": "2024-01-02T00:00:00Z",
  "created_at": "2024-01-01T00:00:00Z",
  "completed_at": "2024-01-01T00:01:45Z"
}
```

**状态值**:
- `pending`: 等待处理
- `processing`: 处理中
- `completed`: 已完成
- `failed`: 处理失败

## 分享接口

### 创建分享链接
```http
POST /presentations/{presentation_id}/share
```

**请求体**:
```json
{
  "permission_level": "view",
  "expires_in_days": 7,
  "password": "optional_password"
}
```

**响应**:
```json
{
  "share_id": "uuid",
  "share_url": "https://app.ai-ppt-assistant.com/share/abc123",
  "access_token": "share_token",
  "expires_at": "2024-01-08T00:00:00Z"
}
```

## 错误响应格式

所有API错误都遵循统一格式，同时提供HTTP状态码和业务错误码：

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "请求参数验证失败",
    "details": {
      "field": "email",
      "reason": "邮箱格式不正确",
      "validation_rules": {
        "format": "email",
        "required": true
      }
    }
  },
  "request_id": "req_uuid",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

**HTTP状态码与业务错误码映射**:
- `400 Bad Request` + `VALIDATION_ERROR`: 参数验证失败
- `401 Unauthorized` + `UNAUTHORIZED`: 未授权访问
- `403 Forbidden` + `FORBIDDEN`: 权限不足
- `404 Not Found` + `RESOURCE_NOT_FOUND`: 资源不存在
- `422 Unprocessable Entity` + `BUSINESS_LOGIC_ERROR`: 业务逻辑错误
- `429 Too Many Requests` + `RATE_LIMIT_EXCEEDED`: 请求频率超限
- `500 Internal Server Error` + `INTERNAL_ERROR`: 服务器内部错误
- `502 Bad Gateway` + `AI_SERVICE_ERROR`: AI服务调用失败
- `504 Gateway Timeout` + `GENERATION_TIMEOUT`: 生成超时

**错误详情字段**:
- `field`: 具体的错误字段
- `reason`: 错误原因描述
- `validation_rules`: 验证规则信息（仅验证错误时包含）

## 请求限制和说明

### 认证要求
- 所有API（除注册/登录外）都需要Bearer Token认证
- Token在请求头中传递: `Authorization: Bearer {token}`

### 频率限制
- 普通接口: 100次/分钟
- 生成接口: 10次/小时
- 上传接口: 50次/小时

### 文件大小限制
- 图片: 最大10MB
- 文档: 最大50MB

### 业务限制
- 单个演示文稿最多100张幻灯片
- 幻灯片生成数量: 3-20张
- 输入内容最大50000字符

### 开发环境配置
- **Base URL**: `http://localhost:8000/api/v1`
- **API文档**: `http://localhost:8000/api/v1/docs`
- **静态文件**: `http://localhost:8000/uploads/`

### 实现状态说明

**✅ 完全实现的功能**:
- 用户认证和授权
- 演示文稿CRUD操作
- AI流式生成
- 文件上传处理
- 图标搜索 (模拟数据)
- 主题管理
- 图片生成
- 标题生成

**⚠️ 部分实现的功能**:
- 大纲生成 (有实现问题，需要修复)
- 向量搜索 (相似度计算异常)

**📋 待实现的功能**:
- 幻灯片导出为PPTX
- 分享链接生成
- 高级主题配置
- 批量操作接口

### 前端联调注意事项

1. **状态码处理**: 严格按照HTTP状态码判断请求结果
2. **流式接口**: SSE接口需要特殊处理，支持断线重连
3. **文件上传**: 使用FormData格式，注意文件大小限制
4. **错误处理**: 统一处理错误响应格式
5. **认证状态**: 妥善处理Token过期和刷新
6. **请求超时**: 生成接口可能耗时较长，设置合适的超时时间

### 测试建议

建议前端开发时先测试以下稳定接口:
1. 认证流程 (`/auth/register`, `/auth/login`)
2. 用户信息 (`/users/me`)
3. 演示文稿管理 (`/presentations`)
4. 文件上传 (`/files/upload`)
5. 模型配置 (`/models`)
6. 主题管理 (`/themes`)

对于AI生成功能，建议循序渐进:
1. 先测试基础生成任务创建
2. 再测试流式生成接口
3. 最后测试高级功能（图片、标题生成）

## 图片与图标服务

### 搜索图片
```http
GET /images/search
```
**说明**: 从内部或外部图库搜索图片。

**查询参数**:
- `query`: 搜索关键词
- `source`: 来源 (e.g., `internal`, `pexels`, `unsplash`)
- `page`: 页码
- `limit`: 每页数量

**响应**:
```json
{
  "data": [
    {
      "id": "img_uuid_1",
      "url": "https://example.com/image1.jpg",
      "preview_url": "https://example.com/image1_preview.jpg",
      "source": "pexels",
      "tags": ["office", "work", "computer"]
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150
  }
}
```

### 搜索图标
```http
GET /icons/search
```
**说明**: 从本地向量化图标库中搜索匹配的图标。

**查询参数**:
- `query`: 搜索关键词
- `limit`: 返回数量

**响应**:
```json
{
  "data": [
    {
      "id": "icon_uuid_1",
      "name": "light_bulb",
      "url": "https://example.com/icons/light_bulb.svg",
      "tags": ["idea", "light", "inspiration"]
    }
  ]
}
```

---

## 📝 变更历史

### v1.1 (2025-06-25)

**🚨 重大变更**:
- **移除字段**: 在AI生成接口中移除 `description` 字段
  - 受影响接口: `POST /generate/create`, `POST /generate/outline`
  - 替代方案: 将描述内容合并到 `input_content` 字段
  - 迁移建议: 前端调用时将原 `description` 和 `input_content` 合并传递

**🔧 技术改进**:
- **增强验证**: 为 `title` 和 `input_content` 添加最小长度验证（min_length=1）
- **错误处理**: 空字符串输入现在返回422错误码而非200
- **文档完善**: 添加详细的迁移指南和示例代码

**🐛 问题修复**:
- 修复了单元测试中的Mock服务语义相似度计算问题
- 修复了Prompt模板系统中的字段引用错误
- 修复了Schema验证逻辑，确保空值被正确拒绝

**📚 文档更新**:
- 更新了所有API示例以反映新的字段结构
- 添加了变更说明和迁移指南
- 完善了错误码和状态码说明
- 优化了请求示例的实用性

### v1.0 (2025-06-01)

**🎉 初始版本**:
- 完整的用户认证系统
- 演示文稿CRUD操作
- AI流式生成功能
- 文件上传和管理
- 主题和图标管理
- 基础的API文档结构 