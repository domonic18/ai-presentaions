"""
演示文稿Schema定义
包含演示文稿CRUD和AI生成相关的Schema
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

from .document import BaseDocumentResponse
from .theme import CustomThemeResponse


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
    user_id: str = Field(..., description="用户ID")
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
    
    # 关联数据
    custom_theme: Optional[CustomThemeResponse] = Field(None, description="自定义主题信息")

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
    data: List[PresentationResponse] = Field(..., description="演示文稿列表")
    pagination: PaginationInfo = Field(..., description="分页信息")

    model_config = ConfigDict(from_attributes=True)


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
    presentation_id: str = Field(..., description="演示文稿ID")
    outline: List[OutlineItem] = Field(..., description="大纲列表")
    title: str = Field(..., description="演示文稿标题")
    estimated_duration: int = Field(..., description="预估演示时长(分钟)")

    model_config = ConfigDict(from_attributes=True)


class GenerationRequest(BaseModel):
    """AI生成请求"""
    title: str = Field(..., min_length=1, description="演示文稿标题")
    input_content: str = Field(..., min_length=1, description="输入内容")
    slide_count: int = Field(default=8, ge=3, le=20, description="幻灯片数量")
    theme: Optional[str] = Field("default", description="主题")
    language: str = Field("zh-CN", description="语言")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")
    outline: Optional[List[OutlineItem]] = Field(None, description="预设大纲")


class GenerationResponse(BaseModel):
    """生成响应"""
    presentation_id: str = Field(..., description="演示文稿ID")
    session_token: str = Field(..., description="会话令牌")
    status: str = Field("created", description="生成状态")

    model_config = ConfigDict(from_attributes=True)


class TitleGenerationRequest(BaseModel):
    """标题生成请求"""
    presentation_id: Optional[str] = Field(None, description="演示文稿ID")
    content: Optional[str] = Field(None, description="内容（用于生成标题）")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")


class TitleGenerationResponse(BaseModel):
    """标题生成响应"""
    title: str = Field(..., description="演示文稿标题")
    slide_titles: List[str] = Field(default_factory=list, description="幻灯片标题列表")

    model_config = ConfigDict(from_attributes=True)


class OutlineResponse(BaseModel):
    """大纲生成响应"""
    outline: List[Dict[str, Any]] = Field(..., description="大纲数据")
    slide_count: int = Field(..., description="幻灯片数量")
    status: str = Field(default="success", description="生成状态")

    model_config = ConfigDict(from_attributes=True)


class ImageGenerationRequest(BaseModel):
    """图片生成请求"""
    prompt: str = Field(..., description="图片生成提示词")
    ai_model_name: Optional[str] = Field(None, description="AI模型名称")
    quality: Optional[str] = Field("standard", description="图片质量")
    size: Optional[str] = Field("1024x1024", description="图片尺寸")
    width: Optional[int] = Field(1024, description="图片宽度")
    height: Optional[int] = Field(1024, description="图片高度")
    theme_prompt: Optional[str] = Field(None, description="主题提示词")

    model_config = ConfigDict(from_attributes=True)


# ===== 文件上传相关模型 =====

class FileUploadResponse(BaseModel):
    """文件上传响应"""
    file_id: str = Field(..., description="文件ID")
    file_url: str = Field(..., description="文件URL")
    file_name: str = Field(..., description="文件名")
    file_size: int = Field(..., description="文件大小")
    mime_type: str = Field(..., description="MIME类型")
    scan_status: str = Field("clean", description="扫描状态")
    upload_timestamp: datetime = Field(..., description="上传时间")

    model_config = ConfigDict(from_attributes=True) 