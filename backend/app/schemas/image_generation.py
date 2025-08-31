"""
图片生成相关Schema定义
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
    items: list[GeneratedImageResponse] = Field(..., description="图片列表")
    total: int = Field(..., description="图片总数")
    skip: int = Field(..., description="跳过数量")
    limit: int = Field(..., description="限制数量")
    
    class Config:
        from_attributes = True


class ImageGenerationRequest(BaseModel):
    """图片生成请求"""
    prompt: str = Field(..., min_length=1, max_length=1000, description="生成图片的提示词")
    model_name: Optional[str] = Field(None, description="指定生成模型")
    width: Optional[int] = Field(1024, gt=0, le=2048, description="图片宽度")
    height: Optional[int] = Field(1024, gt=0, le=2048, description="图片高度")
    style: Optional[str] = Field(None, description="图片风格")
    quality: Optional[str] = Field(None, description="图片质量")
    
    # MetaInsight搜索配置参数
    search_enabled: Optional[bool] = Field(True, description="是否启用MetaInsight智能搜索")
    match_threshold: Optional[int] = Field(70, ge=50, le=95, description="匹配阈值百分比")
    confidence_threshold: Optional[int] = Field(50, ge=30, le=80, description="置信度阈值百分比")
    search_limit: Optional[int] = Field(3, ge=1, le=10, description="搜索结果数量限制")
    
    class Config:
        from_attributes = True


class ImageGenerationImageInfo(BaseModel):
    """图片生成响应中的图片信息"""
    id: str = Field(..., description="图片ID")
    url: str = Field(..., description="图片访问URL（COS预签名URL或原始URL）")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    prompt: str = Field(..., description="生成提示词")
    model_name: str = Field(..., description="生成模型名称")
    width: Optional[int] = Field(None, description="图片宽度")
    height: Optional[int] = Field(None, description="图片高度")
    storage_type: str = Field(..., description="存储类型：cos或direct")
    is_cos_stored: bool = Field(False, description="是否存储在COS")
    expires_at: Optional[datetime] = Field(None, description="URL过期时间（仅预签名URL）")
    
    class Config:
        from_attributes = True


class ImageGenerationResponse(BaseModel):
    """图片生成响应"""
    success: bool = Field(..., description="生成是否成功")
    reused: bool = Field(False, description="是否复用了已存在的图片")
    image: Optional[ImageGenerationImageInfo] = Field(None, description="图片信息")
    message: str = Field(..., description="响应消息")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        from_attributes = True