"""
生成图片Schema定义
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class GeneratedImageBase(BaseModel):
    """生成图片基础字段"""
    prompt: str = Field(..., min_length=1, description="生成图片的提示词")
    image_url: str = Field(..., description="图片URL")
    model_name: str = Field(..., description="生成模型名称")
    width: Optional[int] = Field(None, gt=0, description="图片宽度")
    height: Optional[int] = Field(None, gt=0, description="图片高度")


class GeneratedImageCreate(GeneratedImageBase):
    """创建生成图片请求"""
    pass


class GeneratedImageResponse(GeneratedImageBase):
    """生成图片响应"""
    id: str = Field(..., description="图片ID")
    user_id: str = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class GeneratedImageListResponse(BaseModel):
    """生成图片列表响应"""
    images: list[GeneratedImageResponse] = Field(..., description="图片列表")
    total: int = Field(..., description="图片总数")
    
    class Config:
        from_attributes = True


class ImageGenerationRequest(BaseModel):
    """图片生成请求"""
    prompt: str = Field(..., min_length=1, max_length=1000, description="生成图片的提示词")
    model_name: Optional[str] = Field(None, description="指定生成模型")
    width: Optional[int] = Field(1024, gt=0, le=2048, description="图片宽度")
    height: Optional[int] = Field(1024, gt=0, le=2048, description="图片高度")
    style: Optional[str] = Field(None, description="图片风格")
    
    class Config:
        from_attributes = True 