"""
幻灯片相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


# 基础内容模型
class HeadingModel(BaseModel):
    """项目标题和描述模型"""
    heading: str = Field(..., description="项目标题")
    description: str = Field(..., description="项目描述")


class SlideContentModel(BaseModel):
    """幻灯片内容基础模型"""
    title: str = Field(..., description="幻灯片标题")


# 各种类型的内容模型
class Type1Content(SlideContentModel):
    """Type 1 - 标题+描述+图片"""
    body: str = Field(..., description="主要描述文本")
    image_prompts: List[str] = Field(default=[], description="图片生成提示词列表")


class Type2Content(SlideContentModel):
    """Type 2 - 标题+项目列表"""
    body: List[HeadingModel] = Field(..., description="项目列表")


class Type3Content(SlideContentModel):
    """Type 3 - 标题+项目列表+图片"""
    body: List[HeadingModel] = Field(..., description="项目列表")
    image_prompts: List[str] = Field(default=[], description="图片生成提示词列表")


class Type4Content(SlideContentModel):
    """Type 4 - 标题+项目列表+多图片"""
    body: List[HeadingModel] = Field(..., description="项目列表")
    image_prompts: List[str] = Field(default=[], description="图片生成提示词列表")


class Type5Content(SlideContentModel):
    """Type 5 - 标题+描述+图表"""
    body: str = Field(..., description="主要描述文本")
    chart_data: Dict[str, Any] = Field(default={}, description="图表数据")


class Type6Content(SlideContentModel):
    """Type 6 - 标题+描述+项目列表"""
    body: str = Field(..., description="主要描述文本")
    items: List[HeadingModel] = Field(..., description="项目列表")


class Type7Content(SlideContentModel):
    """Type 7 - 标题+项目列表+图标"""
    body: List[HeadingModel] = Field(..., description="项目列表")
    icons: List[str] = Field(default=[], description="图标列表")


class Type8Content(SlideContentModel):
    """Type 8 - 标题+描述+项目列表+图标"""
    body: str = Field(..., description="主要描述文本")
    items: List[HeadingModel] = Field(..., description="项目列表")
    icons: List[str] = Field(default=[], description="图标列表")


class Type9Content(SlideContentModel):
    """Type 9 - 标题+项目列表+图表"""
    body: List[HeadingModel] = Field(..., description="项目列表")
    chart_data: Dict[str, Any] = Field(default={}, description="图表数据")


# 联合类型用于处理所有内容类型
SlideContentUnion = Union[
    Type1Content, Type2Content, Type3Content, Type4Content, Type5Content,
    Type6Content, Type7Content, Type8Content, Type9Content
]


class SlideProperties(BaseModel):
    """幻灯片属性配置"""
    design_index: int = Field(default=1, description="设计变体索引")
    image_position: str = Field(default="right", description="图片位置")
    animation: Optional[str] = Field(None, description="动画效果")
    background: Optional[str] = Field(None, description="背景设置")


class SlideContent(BaseModel):
    """单个幻灯片内容（改进版）"""
    title: Optional[str] = None
    content: Optional[Union[Dict[str, Any], SlideContentUnion]] = None
    layout_type: int = Field(default=1, ge=1, le=9, description="幻灯片类型(1-9)")
    images: Optional[List[str]] = Field(default=[], description="图片路径列表")
    icons: Optional[List[str]] = Field(default=[], description="图标路径列表")
    charts: Optional[List[Dict[str, Any]]] = Field(default=[], description="图表配置列表")
    properties: Optional[SlideProperties] = Field(default=None, description="布局属性配置")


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


class OutlineResponse(BaseModel):
    """大纲生成响应"""
    outline: List[OutlineItem] = Field(..., description="生成的大纲列表")
    slide_count: int = Field(..., description="实际生成的幻灯片数量")
    status: str = Field(default="success", description="生成状态")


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