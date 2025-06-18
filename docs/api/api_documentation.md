# AI幻灯片助手 API 文档

## 概述

AI幻灯片助手提供RESTful API接口，支持用户认证、幻灯片管理、AI生成等功能。API采用JSON格式进行数据交换，支持流式输出。

**Base URL**: `https://api.ai-ppt-assistant.com/api/v1`

**认证方式**: Bearer Token (JWT)

## 认证相关接口

### 用户注册
```http
POST /auth/register
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "full_name": "张三"
}
```

**响应**:
```json
{
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "张三",
    "is_active": true
  },
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

### 用户登录
```http
POST /auth/login
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**响应**:
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer",
  "expires_in": 3600
}
```

## 幻灯片管理接口

### 获取用户幻灯片列表
```http
GET /presentations
```

**查询参数**:
- `page`: 页码 (默认: 1)
- `limit`: 每页数量 (默认: 10)
- `search`: 搜索关键词

**响应**:
```json
{
  "data": [
    {
      "id": "uuid",
      "title": "幻灯片标题",
      "description": "幻灯片描述",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z",
      "slide_count": 10,
      "is_public": false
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

### 获取幻灯片详情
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
      "name": "默认主题",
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

## 幻灯片生成接口

### 创建生成任务
```http
POST /presentations/generate/create
```

**请求体**:
```json
{
  "title": "幻灯片标题",
  "description": "幻灯片描述",
  "input_content": "用户输入的原始内容",
  "slide_count": 10,
  "theme": "default",
  "language": "zh-CN",
  "generation_options": {
    "include_images": true,
    "include_charts": false,
    "text_model": "GPT-4o",
    "image_model": "DALL-E-3"
  }
}
```

**响应**:
```json
{
  "presentation_id": "uuid",
  "session_token": "session_uuid",
  "status": "created"
}
```

### 流式生成接口 (SSE)
```http
GET /presentations/generate/stream?presentation_id={id}&session_token={token}
```

**说明**: 该接口使用Server-Sent Events (SSE) 协议进行流式输出

**响应头**:
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
```

**SSE消息格式**:

1. **状态更新消息**:
```
event: status
data: {"type": "status", "status": "正在分析输入内容..."}
```

2. **内容块消息**:
```
event: chunk
data: {
  "type": "chunk", 
  "chunk": "这是生成的文本片段",
  "slide_index": 0,
  "element_type": "content"
}
```

3. **图像生成消息**:
```
event: chunk
data: {
  "type": "chunk",
  "chunk": "https://example.com/image.jpg",
  "slide_index": 1,
  "element_type": "image"
}
```

4. **完成消息**:
```
event: complete
data: {
  "type": "complete",
  "presentation": {
    "id": "uuid",
    "slides": [...]
  }
}
```

**可能的状态值**:
- `正在分析输入内容...`
- `正在生成幻灯片大纲...`
- `正在生成第 N 张幻灯片...`
- `正在生成配图...`
- `生成完成`

### 获取生成状态
```http
GET /presentations/generate/status/{session_token}
```

**响应**:
```json
{
  "session_token": "session_uuid",
  "status": "generating",
  "progress": 60,
  "current_step": "正在生成第 6 张幻灯片...",
  "estimated_time_remaining": 120
}
```

## 幻灯片编辑接口

### 更新幻灯片内容
```http
PUT /presentations/{presentation_id}/slides/{slide_id}
```

**请求体**:
```json
{
  "content": {
    "title": "更新后的标题",
    "text": "更新后的内容"
  },
  "styles": {
    "background_color": "#ffffff"
  }
}
```

### 添加新幻灯片
```http
POST /presentations/{presentation_id}/slides
```

**请求体**:
```json
{
  "slide_index": 5,
  "layout_type": 1,
  "content": {
    "title": "新幻灯片标题"
  }
}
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
- `type`: 文件类型 (image, document)

**响应**:
```json
{
  "file_id": "uuid",
  "file_url": "https://example.com/uploads/file.jpg",
  "file_name": "original_name.jpg",
  "file_size": 1024000,
  "mime_type": "image/jpeg"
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
      "id": "uuid",
      "name": "商务主题",
      "description": "适合商务演示的专业主题",
      "preview_url": "https://example.com/theme-preview.jpg",
      "color_scheme": {
        "primary": "#2563eb",
        "secondary": "#f1f5f9"
      },
      "is_system": true
    }
  ]
}
```

### 应用主题
```http
POST /presentations/{presentation_id}/theme
```

**请求体**:
```json
{
  "theme_id": "uuid",
  "custom_colors": {
    "primary": "#ff6b6b",
    "secondary": "#4ecdc4"
  }
}
```

## 导出接口

### 导出为PowerPoint
```http
POST /presentations/{presentation_id}/export/pptx
```

**请求体**:
```json
{
  "format": "pptx",
  "quality": "high",
  "include_animations": true
}
```

**响应**:
```json
{
  "export_id": "uuid",
  "download_url": "https://example.com/exports/presentation.pptx",
  "expires_at": "2024-01-02T00:00:00Z"
}
```

### 导出为PDF
```http
POST /presentations/{presentation_id}/export/pdf
```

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

所有API错误都遵循统一格式：

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "请求参数验证失败",
    "details": {
      "field": "email",
      "reason": "邮箱格式不正确"
    }
  },
  "request_id": "req_uuid"
}
```

**常见错误码**:
- `UNAUTHORIZED`: 未授权访问
- `FORBIDDEN`: 权限不足
- `VALIDATION_ERROR`: 参数验证失败
- `RESOURCE_NOT_FOUND`: 资源不存在
- `RATE_LIMIT_EXCEEDED`: 请求频率超限
- `INTERNAL_ERROR`: 服务器内部错误
- `AI_SERVICE_ERROR`: AI服务调用失败
- `GENERATION_TIMEOUT`: 生成超时

## 请求限制

- **认证**: 所有API（除注册/登录外）都需要Bearer Token认证
- **频率限制**: 
  - 普通接口: 100次/分钟
  - 生成接口: 10次/小时
  - 上传接口: 50次/小时
- **文件大小限制**:
  - 图片: 最大10MB
  - 文档: 最大50MB
- **幻灯片数量限制**: 单个演示文稿最多100张幻灯片 