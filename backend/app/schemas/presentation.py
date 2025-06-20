"""
幻灯片相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict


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
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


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
    presentations: List[PresentationResponse]
    total: int
    page: int
    size: int


class GenerationRequest(BaseModel):
    """内容生成请求"""
    topic: str
    requirement: Optional[str] = ""
    slide_count: int = 10
    style: Optional[str] = "professional"
    audience: Optional[str] = "general"


class GenerationResponse(BaseModel):
    """生成响应"""
    session_token: str
    presentation_id: str
    estimated_time: int

    model_config = ConfigDict(from_attributes=True)


class SlideCreate(BaseModel):
    """创建幻灯片请求"""
    slide_index: int
    layout_type: int = 1
    content: Dict[str, Any] = {}
    styles: Dict[str, Any] = {}


class SlideResponse(BaseModel):
    """幻灯片响应模型"""
    id: UUID
    slide_index: int
    layout_type: int
    content: Dict[str, Any]
    styles: Dict[str, Any]
    presentation_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SlideUpdate(BaseModel):
    """更新幻灯片请求"""
    layout_type: Optional[int] = None
    content: Optional[Dict[str, Any]] = None
    styles: Optional[Dict[str, Any]] = None 