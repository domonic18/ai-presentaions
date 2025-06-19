"""
幻灯片相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel


# 请求模型
class CreatePresentationRequest(BaseModel):
    """创建幻灯片请求模型"""
    title: str
    description: str = ""
    theme_id: Optional[str] = None


# 响应模型
class PresentationResponse(BaseModel):
    """幻灯片响应模型"""
    id: str
    title: str
    description: str
    theme_id: Optional[str] = None
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PresentationListResponse(BaseModel):
    """幻灯片列表响应模型"""
    presentations: List[PresentationResponse]
    total: int
    page: int
    size: int


class SlideBase(BaseModel):
    """幻灯片基础模型"""
    slide_index: int
    layout_type: int = 1
    content: Dict[str, Any] = {}
    styles: Dict[str, Any] = {}


class SlideCreate(SlideBase):
    """幻灯片创建模型"""
    pass


class SlideUpdate(BaseModel):
    """幻灯片更新模型"""
    slide_index: Optional[int] = None
    layout_type: Optional[int] = None
    content: Optional[Dict[str, Any]] = None
    styles: Optional[Dict[str, Any]] = None


class SlideInDB(SlideBase):
    """数据库中的幻灯片模型"""
    id: UUID
    presentation_id: UUID
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Slide(SlideInDB):
    """返回给前端的幻灯片模型"""
    pass


class PresentationBase(BaseModel):
    """幻灯片演示文稿基础模型"""
    title: str
    description: Optional[str] = None
    theme_settings: Dict[str, Any] = {}
    is_public: bool = False


class PresentationCreate(PresentationBase):
    """幻灯片演示文稿创建模型"""
    pass


class PresentationUpdate(BaseModel):
    """幻灯片演示文稿更新模型"""
    title: Optional[str] = None
    description: Optional[str] = None
    theme_settings: Optional[Dict[str, Any]] = None
    is_public: Optional[bool] = None


class PresentationInDB(PresentationBase):
    """数据库中的幻灯片演示文稿模型"""
    id: UUID
    owner_id: UUID
    is_template: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Presentation(PresentationInDB):
    """返回给前端的幻灯片演示文稿模型"""
    slide_count: Optional[int] = None


class PresentationWithSlides(Presentation):
    """包含幻灯片页面的演示文稿模型"""
    slides: List[Slide] = []


class PresentationList(BaseModel):
    """幻灯片列表响应模型"""
    data: List[Presentation]
    pagination: Dict[str, Any]


class PresentationGenerate(BaseModel):
    """幻灯片生成请求模型"""
    title: str
    description: str
    slide_count: int = 10
    theme: Optional[str] = "default"
    text_model: Optional[str] = None
    image_model: Optional[str] = None 