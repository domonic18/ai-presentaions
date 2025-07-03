"""
幻灯片相关的Pydantic模型
用于API请求和响应的数据验证
完全向前端Prisma模型看齐
"""

from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from uuid import UUID
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class DocumentType(str, Enum):
    """文档类型枚举"""
    NOTE = "NOTE"
    DOCUMENT = "DOCUMENT"
    DRAWING = "DRAWING"
    DESIGN = "DESIGN"
    STICKY_NOTES = "STICKY_NOTES"
    MIND_MAP = "MIND_MAP"
    RAG = "RAG"
    RESEARCH_PAPER = "RESEARCH_PAPER"
    FLIPBOOK = "FLIPBOOK"
    PRESENTATION = "PRESENTATION"


# ===== 基础文档相关模型 =====

class BaseDocumentBase(BaseModel):
    """基础文档基础模型"""
    title: str = Field(..., description="文档标题")
    type: DocumentType = Field(..., description="文档类型")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: bool = Field(False, description="是否公开")
    document_type: str = Field(..., description="文档类型字符串")


class BaseDocumentCreate(BaseDocumentBase):
    """创建基础文档请求"""
    pass


class BaseDocumentResponse(BaseDocumentBase):
    """基础文档响应模型"""
    id: str = Field(..., description="文档ID")
    user_id: UUID = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = ConfigDict(from_attributes=True)


# ===== 自定义主题相关模型 =====

class CustomThemeBase(BaseModel):
    """自定义主题基础模型"""
    name: str = Field(..., description="主题名称")
    description: Optional[str] = Field(None, description="主题描述")
    logo_url: Optional[str] = Field(None, description="主题Logo URL")
    is_public: bool = Field(False, description="是否公开")
    theme_data: Dict[str, Any] = Field(..., description="完整的主题配置")


class CustomThemeCreate(CustomThemeBase):
    """创建自定义主题请求"""
    pass


class CustomThemeResponse(CustomThemeBase):
    """自定义主题响应模型"""
    id: str = Field(..., description="主题ID")
    user_id: UUID = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = ConfigDict(from_attributes=True)


# ===== 演示文稿相关模型 =====

class PresentationBase(BaseModel):
    """演示文稿基础模型"""
    content: Dict[str, Any] = Field(..., description="演示文稿内容，包含幻灯片、主题等")
    theme: str = Field("default", description="主题名称")
    image_model: Optional[str] = Field(None, description="用于生成图片的模型")
    presentation_style: Optional[str] = Field(None, description="演示文稿样式")
    language: str = Field("en-US", description="演示文稿语言")
    outline: Optional[List[str]] = Field(None, description="演示文稿大纲")
    template_id: Optional[str] = Field(None, description="模板ID")
    custom_theme_id: Optional[str] = Field(None, description="自定义主题ID")


class PresentationCreate(BaseModel):
    """创建演示文稿请求"""
    # 基础文档信息
    title: str = Field(..., description="演示文稿标题")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: bool = Field(False, description="是否公开")
    
    # 演示文稿内容
    content: Dict[str, Any] = Field(default_factory=dict, description="演示文稿内容")
    theme: str = Field("default", description="主题名称")
    image_model: Optional[str] = Field(None, description="图片生成模型")
    presentation_style: Optional[str] = Field(None, description="演示文稿样式")
    language: str = Field("zh-CN", description="演示文稿语言")
    outline: Optional[List[str]] = Field(None, description="演示文稿大纲")
    template_id: Optional[str] = Field(None, description="模板ID")
    custom_theme_id: Optional[str] = Field(None, description="自定义主题ID")


class PresentationUpdate(BaseModel):
    """更新演示文稿请求"""
    # 基础文档信息
    title: Optional[str] = Field(None, description="演示文稿标题")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: Optional[bool] = Field(None, description="是否公开")
    
    # 演示文稿内容
    content: Optional[Dict[str, Any]] = Field(None, description="演示文稿内容")
    theme: Optional[str] = Field(None, description="主题名称")
    image_model: Optional[str] = Field(None, description="图片生成模型")
    presentation_style: Optional[str] = Field(None, description="演示文稿样式")
    language: Optional[str] = Field(None, description="演示文稿语言")
    outline: Optional[List[str]] = Field(None, description="演示文稿大纲")
    template_id: Optional[str] = Field(None, description="模板ID")
    custom_theme_id: Optional[str] = Field(None, description="自定义主题ID")


class PresentationResponse(BaseModel):
    """演示文稿响应模型"""
    # 基础文档信息
    id: str = Field(..., description="演示文稿ID")
    title: str = Field(..., description="演示文稿标题")
    type: DocumentType = Field(..., description="文档类型")
    user_id: UUID = Field(..., description="用户ID")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: bool = Field(..., description="是否公开")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    # 演示文稿特有信息
    content: Dict[str, Any] = Field(..., description="演示文稿内容")
    theme: str = Field(..., description="主题名称")
    image_model: Optional[str] = Field(None, description="图片生成模型")
    presentation_style: Optional[str] = Field(None, description="演示文稿样式")
    language: str = Field(..., description="演示文稿语言")
    outline: Optional[List[str]] = Field(None, description="演示文稿大纲")
    template_id: Optional[str] = Field(None, description="模板ID")
    custom_theme_id: Optional[str] = Field(None, description="自定义主题ID")

    model_config = ConfigDict(from_attributes=True)


# ===== 收藏文档相关模型 =====

class FavoriteDocumentCreate(BaseModel):
    """创建收藏文档请求"""
    document_id: str = Field(..., description="文档ID")


class FavoriteDocumentResponse(BaseModel):
    """收藏文档响应模型"""
    id: UUID = Field(..., description="收藏记录ID")
    document_id: str = Field(..., description="文档ID")
    user_id: UUID = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="创建时间")

    model_config = ConfigDict(from_attributes=True)


# ===== 生成图片相关模型 =====

class GeneratedImageCreate(BaseModel):
    """创建生成图片请求"""
    url: str = Field(..., description="图片URL")
    prompt: str = Field(..., description="生成提示词")


class GeneratedImageResponse(BaseModel):
    """生成图片响应模型"""
    id: str = Field(..., description="图片ID")
    url: str = Field(..., description="图片URL")
    user_id: UUID = Field(..., description="用户ID")
    prompt: str = Field(..., description="生成提示词")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = ConfigDict(from_attributes=True)


# ===== 分页相关模型 =====

class PaginationInfo(BaseModel):
    """分页信息"""
    current_page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页大小")
    total: int = Field(..., description="总数")
    total_pages: int = Field(..., description="总页数")


class PresentationListResponse(BaseModel):
    """演示文稿列表响应"""
    data: List[PresentationResponse]
    pagination: PaginationInfo


# ===== AI生成相关模型 =====

class OutlineItem(BaseModel):
    """大纲条目"""
    slide_index: int = Field(..., description="幻灯片索引,从0开始")
    title: str = Field(..., description="幻灯片标题")
    points: List[str] = Field(..., description="要点列表")
    slide_type: int = Field(default=1, description="幻灯片类型")
    needs_image: bool = Field(default=False, description="是否需要配图")


class OutlineGenerationRequest(BaseModel):
    """大纲生成请求"""
    topic: str = Field(..., min_length=1, max_length=200, description="演示文稿主题")
    style: Optional[str] = Field("professional", description="演示风格")
    target_audience: Optional[str] = Field("general", description="目标受众")
    slide_count: int = Field(default=5, ge=3, le=20, description="幻灯片数量")
    language: str = Field(default="zh-CN", description="语言")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")


class OutlineGenerationResponse(BaseModel):
    """大纲生成响应"""
    presentation_id: str
    outline: List[OutlineItem]
    title: str
    estimated_duration: int = Field(description="预估演示时长(分钟)")

    model_config = ConfigDict(from_attributes=True)


class GenerationRequest(BaseModel):
    """生成请求"""
    presentation_id: str = Field(..., description="演示文稿ID")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")


class GenerationResponse(BaseModel):
    """生成响应"""
    presentation_id: str
    session_token: str
    status: str = "created"

    model_config = ConfigDict(from_attributes=True)


class TitleGenerationRequest(BaseModel):
    """标题生成请求"""
    presentation_id: str = Field(..., description="演示文稿ID")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")


class TitleGenerationResponse(BaseModel):
    """标题生成响应"""
    presentation_id: str
    title: str
    slide_titles: List[str]

    model_config = ConfigDict(from_attributes=True)


# ===== 文件上传相关模型 =====

class FileUploadResponse(BaseModel):
    """文件上传响应"""
    file_id: str
    file_url: str
    file_name: str
    file_size: int
    mime_type: str
    scan_status: str = "clean"
    upload_timestamp: datetime 