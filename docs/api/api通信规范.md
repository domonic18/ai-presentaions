# AI幻灯片助手 API 通信规范

## 概述

AI幻灯片助手提供RESTful API接口，支持用户认证、幻灯片管理、AI生成等功能。API采用JSON格式进行数据交换，支持流式输出。

**主要功能模块**:
- **认证模块** (`/auth`): 用户注册、登录、认证
- **用户管理** (`/users`): 用户信息管理
- **演示文稿管理** (`/presentations`): 基础CRUD操作及幻灯片管理
- **幻灯片管理** (`/slides`): 独立的幻灯片CRUD操作
- **AI生成** (`/generate`): AI自动生成幻灯片和图片
- **文件管理** (`/files`): 文件上传和管理
- **AI模型** (`/models`): 可用模型查询
- **图标服务** (`/icons`): 图标搜索和管理
- **主题管理** (`/themes`): 主题配置和管理

**Base URL**: `http://localhost:8000/api/v1` (开发环境)

**认证方式**: Bearer Token (JWT)

**Content-Type**: `application/json` (除非特别说明)

**API版本管理**:
- 当前版本: v1
- 支持的版本: v1
- 弃用通知: 当接口即将弃用时，响应头将包含 `Deprecation: true; sunset="YYYY-MM-DD"`
- 版本兼容: 向后兼容至少12个月

## 1. 认证相关接口

### 1.1 用户注册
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

**响应** (201 Created):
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

**错误响应**:
- 400: 邮箱已存在
- 422: 输入验证失败

### 1.2 用户登录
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

**错误响应**:
- 401: 用户名或密码错误
- 401: 用户已被禁用

## 2. 用户管理接口

### 2.1 获取当前用户信息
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

### 2.2 更新当前用户信息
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

## 3. 演示文稿管理接口

### 3.1 获取演示文稿列表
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

### 3.2 创建演示文稿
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

**响应** (201 Created):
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

### 3.3 获取演示文稿详情
```http
GET /presentations/{presentation_id}
```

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
        "content": ["内容文本"],
        "images": [{"url": "/uploads/image1.jpg", "alt": "图片描述"}]
      },
      "styles": {
        "background": "#ffffff",
        "fontSize": "16px"
      }
    }
  ]
}
```

### 3.4 更新演示文稿
```http
PUT /presentations/{presentation_id}
```

**请求体**:
```json
{
  "title": "更新的标题",
  "description": "更新的描述",
  "theme_id": "business"
}
```

**响应**: 返回更新后的演示文稿详情 (同3.3格式)

### 3.5 删除演示文稿
```http
DELETE /presentations/{presentation_id}
```

**响应**: 204 No Content

### 3.6 创建幻灯片
```http
POST /presentations/{presentation_id}/slides
```

**请求体**:
```json
{
  "slide_index": 0,
  "layout_type": 1,
  "content": {
    "title": "幻灯片标题",
    "content": ["内容文本"]
  },
  "styles": {
    "background": "#ffffff"
  }
}
```

**响应** (201 Created):
```json
{
  "id": "uuid",
  "slide_index": 0,
  "layout_type": 1,
  "content": {
    "title": "幻灯片标题",
    "content": ["内容文本"]
  },
  "styles": {
    "background": "#ffffff"
  },
  "presentation_id": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 3.7 批量更新幻灯片
```http
PUT /presentations/{presentation_id}/slides/batch
```

**请求体**:
```json
{
  "slides": [
    {
      "id": "uuid",
      "slide_index": 0,
      "layout_type": 1,
      "content": {"title": "更新的标题"},
      "styles": {"background": "#f0f0f0"}
    }
  ]
}
```

**响应**: 返回更新后的幻灯片列表

## 4. 幻灯片操作接口

### 4.1 获取单个幻灯片
```http
GET /slides/{slide_id}
```

**响应**:
```json
{
  "id": "uuid",
  "slide_index": 0,
  "layout_type": 1,
  "content": {
    "title": "幻灯片标题",
    "content": ["内容文本"]
  },
  "styles": {
    "background": "#ffffff"
  },
  "presentation_id": "uuid",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 4.2 更新幻灯片
```http
PUT /slides/{slide_id}
```

**请求体**:
```json
{
  "layout_type": 2,
  "content": {
    "title": "新标题",
    "content": ["新内容"]
    },
  "styles": {
    "background": "#f5f5f5"
  }
}
```

**响应**: 返回更新后的幻灯片信息

### 4.3 删除幻灯片
```http
DELETE /slides/{slide_id}
```

**响应**: 204 No Content

## 5. AI生成接口

### 5.1 开始生成演示文稿
```http
POST /generate/data
```

**请求体**:
```json
{
  "title": "AI技术发展",
  "input_content": "人工智能技术的发展历程和未来趋势",
  "slide_count": 8,
  "theme": "default",
  "language": "zh-CN",
  "tone": "professional",
  "ai_model_name": "gpt-4",
  "generation_options": {
    "include_images": true,
    "include_charts": false
  }
}
```

**响应**:
```json
{
  "presentation_id": "uuid",
  "session_token": "uuid",
  "status": "created"
}
```

### 5.2 监听生成进度 (SSE)
```http
GET /generate/stream?session_token={session_token}&user_id={user_id}
```

**说明**: Server-Sent Events流式接口

**响应流示例**:
```
event: progress
data: {"progress": 10, "message": "正在生成大纲..."}

event: outline
data: {"outline": [{"slide_index": 0, "title": "标题页", "points": ["介绍AI技术"]}]}

event: slide
data: {"slide_index": 0, "content": {"title": "AI技术发展", "content": ["人工智能的发展历程"]}}

event: complete
data: {"presentation_id": "uuid", "status": "completed"}
```

### 5.3 生成大纲
```http
POST /generate/outline
```

**请求体**:
```json
{
  "title": "AI技术发展",
  "input_content": "人工智能技术的发展历程",
  "slide_count": 8,
  "ai_model_name": "gpt-4"
}
```

**响应**:
```json
{
  "outline": [
    {
      "slide_index": 0,
      "title": "AI技术概述",
      "points": ["定义与特点", "发展历程"],
      "slide_type": 1,
      "needs_image": true
    }
  ],
  "slide_count": 8,
  "status": "success"
}
```

### 5.4 生成标题
```http
POST /generate/title
```

**请求体**:
```json
{
  "presentation_id": "uuid",
  "ai_model_name": "gpt-4"
}
```

**响应**:
```json
{
  "presentation_id": "uuid",
  "title": "AI技术发展与未来趋势",
  "slide_titles": [
    "AI技术概述",
    "发展历程",
    "当前应用",
    "未来趋势"
  ]
}
```

### 5.5 生成图片
```http
POST /generate/image
```

**请求体**:
```json
{
  "prompt": "modern office with computers and AI technology",
  "ai_model_name": "dall-e-3",
  "quality": "hd",
  "size": "1024x1024",
  "theme_prompt": "professional business presentation"
}
```

**响应**:
```json
{
  "image_url": "https://example.com/generated-image.jpg",
  "prompt": "modern office with computers and AI technology",
  "model": "dall-e-3",
  "status": "success"
}
```

## 6. 文件管理接口

### 6.1 上传文件
```http
POST /files/upload
```

**请求格式**: `multipart/form-data`

**请求参数**:
- `file`: 文件数据

**响应**:
```json
{
  "file_id": "uuid",
  "file_url": "/uploads/uuid.jpg",
  "file_name": "example.jpg",
  "file_size": 1024000,
  "mime_type": "image/jpeg",
  "scan_status": "clean",
  "upload_timestamp": "2024-01-01T00:00:00Z"
}
```

**限制**:
- 最大文件大小: 10MB
- 支持格式: jpg, jpeg, png, gif, pdf, doc, docx, txt, ppt, pptx

## 7. AI模型配置接口

### 7.1 获取可用模型列表
```http
GET /models
```

**查询参数**:
- `model_type`: 模型类型 (text, image, embedding) [可选]

**响应**:
```json
{
  "models": [
    {
      "name": "gpt-4",
      "display_name": "GPT-4",
      "description": "最先进的语言模型",
      "model_type": "text",
      "provider": "openai",
      "max_tokens": 4096,
      "supports_streaming": true
    }
  ]
}
```

### 7.2 获取默认模型配置
```http
GET /models/defaults
```

**响应**:
```json
{
  "defaults": {
    "text_model": "gpt-4",
    "image_model": "dall-e-3",
    "embedding_model": "text-embedding-ada-002"
  }
}
```

## 8. 图标服务接口

### 8.1 搜索图标
```http
POST /icons/search
```

**请求体**:
```json
{
  "queries": ["business", "technology"],
  "limit": 5,
  "categories": ["office", "tech"]
}
```

**响应**:
```json
{
  "icons": [
    {
      "id": "icon-123",
      "name": "business-chart",
      "url": "/icons/business-chart.svg",
      "tags": ["business", "chart", "analytics"],
      "similarity_score": 0.95
    }
  ],
  "total": 25
}
```

### 8.2 获取图标分类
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

## 9. 主题管理接口

### 9.1 获取主题列表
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
    }
  ]
}
```

### 9.2 获取主题详情
```http
GET /themes/{theme_id}
```

**响应**:
```json
{
  "id": "default",
  "name": "默认主题",
  "description": "简洁大方的默认主题",
  "preview_url": "/themes/default/preview.jpg",
  "color_scheme": {
    "primary": "#3B82F6",
    "secondary": "#64748B"
  },
  "is_system": true,
  "settings": {
    "font_family": "Inter",
    "font_sizes": {
      "title": "2rem",
      "subtitle": "1.5rem",
      "body": "1rem"
    },
    "spacing": {
      "margin": "2rem",
      "padding": "1rem"
    }
  }
}
```

## 10. 错误处理

### 标准错误格式
```json
{
  "detail": "错误描述信息"
}
```

### HTTP状态码

**成功响应**:
- `200 OK`: 请求成功
- `201 Created`: 资源创建成功
- `204 No Content`: 删除成功

**客户端错误**:
- `400 Bad Request`: 请求参数错误
- `401 Unauthorized`: 未认证或认证失败
- `403 Forbidden`: 无权限访问
- `404 Not Found`: 资源不存在
- `409 Conflict`: 资源冲突
- `413 Payload Too Large`: 文件过大
- `422 Unprocessable Entity`: 数据验证失败

**服务端错误**:
- `500 Internal Server Error`: 服务器内部错误
- `502 Bad Gateway`: 网关错误
- `503 Service Unavailable`: 服务不可用

### 认证错误示例
```json
{
  "detail": "Could not validate credentials"
}
```

### 验证错误示例
```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## 11. 幻灯片布局类型说明

| layout_type | 类型名称 | 描述 |
|-------------|----------|------|
| 1 | Type1Content | 标题+描述+图片 |
| 2 | Type2Content | 标题+项目列表 |
| 3 | Type3Content | 标题+项目列表+图片 |
| 4 | Type4Content | 标题+项目列表+多图片 |
| 5 | Type5Content | 标题+描述+图表 |
| 6 | Type6Content | 标题+描述+项目列表 |
| 7 | Type7Content | 标题+项目列表+图标 |
| 8 | Type8Content | 标题+描述+项目列表+图标 |
| 9 | Type9Content | 标题+项目列表+图表 |

## 12. 开发和测试说明

### 12.1 环境配置
- **开发环境**: `http://localhost:8000`
- **API文档**: `http://localhost:8000/api/v1/docs`
- **健康检查**: `http://localhost:8000/health`

### 12.2 认证Token使用
```javascript
// 在请求头中添加认证信息
headers: {
  'Authorization': 'Bearer YOUR_JWT_TOKEN',
  'Content-Type': 'application/json'
}
```

### 12.3 CORS配置
API支持跨域请求，允许的源：
- `http://localhost:3005` (默认前端地址)
- `http://127.0.0.1:3005`

### 12.4 限流说明
- 文件上传: 最大10MB
- AI生成: 每用户每分钟最多5次请求
- 图片生成: 每用户每小时最多20次请求

---

**最后更新**: 2024年12月
**API版本**: v1.0.0 