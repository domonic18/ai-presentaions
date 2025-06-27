"""
幻灯片相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class SlideContent(BaseModel):
    """单个幻灯片内容"""
    title: Optional[str] = None
    content: Optional[str] = None
    layout_type: int = 1
    images: Optional[List[str]] = []
    charts: Optional[List[Dict[str, Any]]] = []
    

class PresentationBase(BaseModel):
    """幻灯片基础信息"""
    title: str
    description: Optional[str] = ""
    theme_id: Optional[str] = None


class PresentationCreate(PresentationBase):
    """创建幻灯片请求"""
    pass


class PresentationResponse(PresentationBase):
    """幻灯片响应模型"""
    id: str
    user_id: str
    slide_count: int = 0
    is_public: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginationInfo(BaseModel):
    """分页信息"""
    page: int
    limit: int
    total: int
    total_pages: int


class PresentationDetailInfo(BaseModel):
    """幻灯片详情信息（用于详情接口）"""
    id: str
    title: str
    description: str
    theme_settings: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SlideDetailInfo(BaseModel):
    """幻灯片页面详情信息"""
    id: str
    slide_index: int
    layout_type: int
    content: Dict[str, Any]
    styles: Dict[str, Any]

    model_config = ConfigDict(from_attributes=True)


class PresentationDetailResponse(BaseModel):
    """幻灯片详情响应（包含presentation信息和slides列表）"""
    presentation: PresentationDetailInfo
    slides: List[SlideDetailInfo]


class PresentationUpdate(BaseModel):
    """更新幻灯片请求"""
    title: Optional[str] = None
    description: Optional[str] = None
    theme_id: Optional[str] = None


class PresentationListResponse(BaseModel):
    """幻灯片列表响应"""
    data: List[PresentationResponse]
    pagination: PaginationInfo


class OutlineItem(BaseModel):
    """大纲条目"""
    slide_index: int = Field(..., description="幻灯片索引,从0开始")
    title: str = Field(..., description="幻灯片标题")
    points: List[str] = Field(..., description="要点列表")
    slide_type: int = Field(default=1, description="幻灯片类型")
    needs_image: bool = Field(default=False, description="是否需要配图")


class GenerationRequest(BaseModel):
    """内容生成请求"""
    title: str = Field(..., min_length=1, max_length=200, description="幻灯片标题，最长200字符")
    input_content: str = Field(..., min_length=1, max_length=50000, description="用户输入的原始内容，最长50000字符")
    slide_count: int = Field(default=8, ge=3, le=20, description="幻灯片数量，3-20之间，默认8")
    theme: str = Field(default="default", description="主题")
    language: str = Field(default="zh-CN", description="语言，支持zh-CN, en-US, ja-JP")
    tone: Optional[str] = Field(None, description="语调风格")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")
    outline: Optional[List[OutlineItem]] = Field(None, description="可选的大纲数据，如果提供则使用，否则后端生成")
    generation_options: Optional[Dict[str, Any]] = {
        "include_images": True,
        "include_charts": False,
        "text_model": "GPT-4o",
        "image_model": "DALL-E-3",
        "temperature": 0.7
    }


class GenerationResponse(BaseModel):
    """生成响应"""
    presentation_id: str
    session_token: str
    status: str = "created"

    model_config = ConfigDict(from_attributes=True)


class ImageGenerationRequest(BaseModel):
    """图片生成请求"""
    prompt: str = Field(..., min_length=1, description="图片生成提示词")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")
    quality: Optional[str] = Field(None, description="图片质量，如standard或hd")
    size: Optional[str] = Field(None, description="图片尺寸，如1024x1024")
    theme_prompt: Optional[str] = Field(None, description="主题风格提示词，如：professional business presentation")


class TitleGenerationRequest(BaseModel):
    """标题生成请求"""
    presentation_id: str = Field(..., description="演示文稿ID")
    ai_model_name: Optional[str] = Field(None, description="指定使用的AI模型名称")


class TitleGenerationResponse(BaseModel):
    """标题生成响应"""
    presentation_id: str
    title: str
    slide_titles: List[str]


class SlideCreate(BaseModel):
    """创建幻灯片请求"""
    slide_index: int
    layout_type: int = 1
    content: Dict[str, Any] = {}
    styles: Dict[str, Any] = {}


class SlideResponse(BaseModel):
    """幻灯片响应模型"""
    id: str
    slide_index: int
    layout_type: int
    content: Dict[str, Any]
    styles: Dict[str, Any]
    presentation_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SlideUpdate(BaseModel):
    """更新幻灯片请求"""
    layout_type: Optional[int] = None
    content: Optional[Dict[str, Any]] = None
    styles: Optional[Dict[str, Any]] = None


class SlideBatchUpdateItem(BaseModel):
    """批量更新单个幻灯片数据"""
    id: str
    slide_index: int
    layout_type: Optional[int] = None
    content: Optional[Dict[str, Any]] = None
    styles: Optional[Dict[str, Any]] = None


class SlideBatchUpdate(BaseModel):
    """批量更新幻灯片请求"""
    slides: List[SlideBatchUpdateItem]


# 文件上传相关schemas
class FileUploadResponse(BaseModel):
    """文件上传响应"""
    file_id: str
    file_url: str
    file_name: str
    file_size: int
    mime_type: str
    scan_status: str = "clean"
    upload_timestamp: datetime 