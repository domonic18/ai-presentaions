# AI幻灯片助手 API 通信规范 v1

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

**Base URL**: `http://localhost:8080/api/v1` (开发环境)

**认证方式**: Bearer Token (JWT)

**Content-Type**: `application/json` (除非特别说明)

**API版本管理**:
- 当前版本: v1
- 支持的版本: v1
- 弃用通知: 当接口即将弃用时，响应头将包含 `Deprecation: true; sunset="YYYY-MM-DD"`
- 版本兼容: 向后兼容至少12个月

## API端点列表

### 认证模块 (`/auth`)
- `POST /auth/register` - 用户注册
- `POST /auth/login` - 用户登录（OAuth2格式）

### 用户管理 (`/users`)
- `GET /users/me` - 获取当前用户信息

### 演示文稿管理 (`/presentations`)
- `GET /presentations` - 获取演示文稿列表
- `POST /presentations` - 创建演示文稿
- `GET /presentations/{id}` - 获取演示文稿详情
- `PUT /presentations/{id}` - 更新演示文稿
- `DELETE /presentations/{id}` - 删除演示文稿
- `GET /presentations/public` - 获取公开演示文稿列表

### 文档管理 (`/documents`)
- `GET /documents` - 获取文档列表
- `GET /documents/{id}` - 获取文档详情
- `GET /documents/public/list` - 获取公开文档列表
- `POST /documents/{id}/favorite` - 添加收藏
- `DELETE /documents/{id}/favorite` - 移除收藏
- `GET /documents/favorites/list` - 获取收藏列表

### AI生成 (`/generate`)
- `POST /generate/slides` - 生成XML格式幻灯片内容
- `POST /generate/outline/markdown` - 生成Markdown格式大纲

### 文件管理 (`/files`)
- `POST /files/upload` - 上传文件

### AI模型 (`/models`)
- `GET /models` - 获取可用AI模型列表
- `GET /models/defaults` - 获取默认模型配置

### 图标服务 (`/icons`)
- `POST /icons/search` - 搜索图标
- `GET /icons/categories` - 获取图标分类

### 主题管理 (`/themes`)
- `GET /themes` - 获取可用主题列表
- `GET /themes/{id}` - 获取主题详情
- `GET /themes/custom/list` - 获取自定义主题列表
- `GET /themes/public/list` - 获取公开主题列表

### 图片管理 (`/images`)
- `GET /images` - 获取生成图片列表
- `GET /images/{id}` - 获取图片详情
- `GET /images/stats/count` - 获取用户图片统计

## 详细API规范

### 1. 认证相关接口

#### 1.1 用户注册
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

**响应** (201 Created):
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "张三",
  "is_active": true,
  "is_superuser": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### 1.2 用户登录
```http
POST /auth/login
```

**请求格式**: `application/x-www-form-urlencoded`

**请求体**:
```
username=user@example.com&password=securepassword123
```

**响应**:
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

### 2. 用户管理接口

#### 2.1 获取当前用户信息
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
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### 3. 演示文稿管理接口

#### 3.1 获取演示文稿列表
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
  "presentations": [
    {
      "id": "uuid",
      "title": "演示文稿标题",
      "description": "演示文稿描述",
      "theme_id": "default",
      "user_id": "uuid",
      "is_public": false,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 50
  }
}
```

#### 3.2 获取公开演示文稿列表
```http
GET /presentations/public
```

**查询参数**: 同3.1

**响应格式**: 同3.1

### 4. 文档管理接口

#### 4.1 获取文档列表
```http
GET /documents
```

**查询参数**:
- `skip`: 跳过的文档数量 (默认: 0)
- `limit`: 返回的文档数量 (默认: 10, 范围: 1-100)
- `document_type`: 文档类型过滤 (可选)
- `search`: 搜索关键词 (可选)
- `is_public`: 是否只显示公开文档 (可选)

**响应**:
```json
{
  "documents": [
    {
      "id": "uuid",
      "title": "文档标题",
      "description": "文档描述",
      "document_type": "presentation",
      "user_id": "uuid",
      "is_public": false,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 50
}
```

### 5. AI生成接口

#### 5.1 生成XML格式幻灯片内容
```http
POST /generate/slides
```

**请求体**:
```json
{
  "title": "演示文稿标题",
  "outline": ["大纲1", "大纲2"],
  "language": "zh",
  "tone": "professional",
  "model": "gpt-4"
}
```

**响应**: 流式响应，返回生成的XML内容

#### 5.2 生成Markdown格式大纲
```http
POST /generate/outline/markdown
```

**请求体**:
```json
{
  "prompt": "演示主题",
  "numberOfCards": 5,
  "language": "zh",
  "model": "gpt-4"
}
```

**响应**: 流式响应，返回生成的Markdown大纲

### 6. 文件管理接口

#### 6.1 上传文件
```http
POST /files/upload
```

**请求格式**: `multipart/form-data`

**请求参数**:
- `file`: 文件数据

**响应**:
```json
{
  "url": "/uploads/filename.jpg",
  "filename": "filename.jpg",
  "content_type": "image/jpeg",
  "size": 1024000
}
```

### 7. AI模型接口

#### 7.1 获取可用模型列表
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
      "capabilities": ["chat", "completion"]
    }
  ],
  "type": "text"
}
```

### 8. 图标服务接口

#### 8.1 搜索图标
```http
POST /icons/search
```

**请求体**:
```json
{
  "queries": ["文档", "图表"],
  "limit": 5,
  "categories": ["office", "business"]
}
```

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
    }
  ]
}
```

### 9. 主题管理接口

#### 9.1 获取可用主题列表
```http
GET /themes
```

**查询参数**:
- `include_custom`: 是否包含自定义主题 (默认: true)
- `include_public`: 是否包含公开主题 (默认: true)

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

### 10. 图片管理接口

#### 10.1 获取生成图片列表
```http
GET /images
```

**查询参数**:
- `skip`: 跳过的图片数量 (默认: 0)
- `limit`: 返回的图片数量 (默认: 10, 范围: 1-100)

**响应**:
```json
{
  "images": [
    {
      "id": "uuid",
      "url": "/uploads/image.jpg",
      "prompt": "生成提示词",
      "model": "dall-e-3",
      "user_id": "uuid",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 50
}
```

## 错误处理

所有API遵循统一的错误响应格式：

```json
{
  "detail": "错误描述信息"
}
```

**常见HTTP状态码**:
- 400: 请求参数错误
- 401: 未认证或认证失败
- 403: 权限不足
- 404: 资源不存在
- 422: 请求参数验证失败
- 500: 服务器内部错误

## 流式响应说明

对于支持流式响应的接口（如AI生成接口），使用标准的文本流格式：

```
data: {"type": "status", "status": "生成中..."}
data: {"type": "chunk", "content": "生成的内容片段"}
data: {"type": "complete", "status": "完成"}
```

## 版本管理

- 当前版本: v1
- API版本通过URL路径前缀区分: `/api/v1/`
- 弃用通知: 响应头包含 `Deprecation: true; sunset="YYYY-MM-DD"`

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