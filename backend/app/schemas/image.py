"""
生成图片Schema定义
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class GeneratedImageBase(BaseModel):
    """生成图片基础字段"""
    prompt: str = Field(..., min_length=1, description="生成图片的提示词")
    image_url: str = Field(..., description="原始图片URL")
    
    # COS存储相关字段
    prompt_hash: Optional[str] = Field(None, description="提示词哈希值")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    cos_bucket: Optional[str] = Field(None, description="COS存储桶名称")
    cos_region: Optional[str] = Field(None, description="COS地域")
    
    # 本地存储相关字段（保持向后兼容）
    local_path: Optional[str] = Field(None, description="本地存储路径")
    access_url: Optional[str] = Field(None, description="本地访问URL")
    is_local_stored: bool = Field(False, description="是否已本地化存储")
    
    # 其他字段
    model_name: str = Field(..., description="生成模型名称")
    width: Optional[int] = Field(None, gt=0, description="图片宽度")
    height: Optional[int] = Field(None, gt=0, description="图片高度")
    file_size: Optional[int] = Field(None, description="文件大小（字节）")
    mime_type: Optional[str] = Field(None, description="MIME类型")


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