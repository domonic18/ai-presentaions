"""
流式生成相关Schema定义
定义SSE事件数据格式
"""

from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field
from datetime import datetime


class StreamEventBase(BaseModel):
    """流式事件基类"""
    event: str = Field(..., description="事件类型")
    data: Dict[str, Any] = Field(..., description="事件数据")


class SlideContentEventData(BaseModel):
    """幻灯片内容事件数据"""
    slide_index: int = Field(..., description="幻灯片索引")
    content_type: str = Field(..., description="内容类型: title/content/image_prompt")
    content: str = Field(..., description="内容")
    progress: float = Field(..., description="生成进度百分比")
    request_id: str = Field(..., description="请求ID")


class ImageReadyEventData(BaseModel):
    """图片就绪事件数据"""
    slide_index: int = Field(..., description="幻灯片索引")
    image_url: str = Field(..., description="图片URL")
    cos_key: Optional[str] = Field(None, description="COS存储键")
    progress: float = Field(..., description="生成进度百分比")
    request_id: str = Field(..., description="请求ID")


class ProgressEventData(BaseModel):
    """进度事件数据"""
    percent: float = Field(..., description="进度百分比")
    message: str = Field(..., description="进度消息")
    request_id: str = Field(..., description="请求ID")


class HeartbeatEventData(BaseModel):
    """心跳事件数据"""
    request_id: str = Field(..., description="请求ID")
    timestamp: str = Field(..., description="时间戳")


class CompleteEventData(BaseModel):
    """完成事件数据"""
    presentation_id: str = Field(..., description="演示文稿ID")
    total_slides: int = Field(..., description="总幻灯片数")
    generated_slides: int = Field(..., description="已生成幻灯片数")
    request_id: str = Field(..., description="请求ID")


class ErrorEventData(BaseModel):
    """错误事件数据"""
    error: str = Field(..., description="错误信息")
    request_id: str = Field(..., description="请求ID")
    code: Optional[str] = Field(None, description="错误代码")


# 具体事件类型
class SlideContentEvent(StreamEventBase):
    """幻灯片内容事件"""
    event: str = "slide_content"
    data: SlideContentEventData


class ImageReadyEvent(StreamEventBase):
    """图片就绪事件"""
    event: str = "image_ready"
    data: ImageReadyEventData


class ProgressEvent(StreamEventBase):
    """进度事件"""
    event: str = "progress"
    data: ProgressEventData


class HeartbeatEvent(StreamEventBase):
    """心跳事件"""
    event: str = "heartbeat"
    data: HeartbeatEventData


class CompleteEvent(StreamEventBase):
    """完成事件"""
    event: str = "complete"
    data: CompleteEventData


class ErrorEvent(StreamEventBase):
    """错误事件"""
    event: str = "error"
    data: ErrorEventData


class StreamGenerationRequest(BaseModel):
    """流式生成请求"""
    request_id: Optional[str] = Field(None, description="请求ID，用于断点续传")
    slide_count: int = Field(..., ge=1, le=50, description="幻灯片数量")
    theme: Optional[str] = Field("professional", description="主题风格")
    language: str = Field("zh-CN", description="语言")
    presentation_style: Optional[str] = Field(None, description="演示文稿样式")
    image_model: Optional[str] = Field(None, description="图片生成模型")


class StreamResponse(BaseModel):
    """流式响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    request_id: str = Field(..., description="请求ID")
    presentation_id: Optional[str] = Field(None, description="演示文稿ID")


# 事件类型映射
EVENT_TYPES = {
    "slide_content": SlideContentEvent,
    "image_ready": ImageReadyEvent,
    "progress": ProgressEvent,
    "heartbeat": HeartbeatEvent,
    "complete": CompleteEvent,
    "error": ErrorEvent
}
