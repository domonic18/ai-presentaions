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
    
    class Config:
        from_attributes = True


class ImageSearchRequest(BaseModel):
    """图片搜索请求"""
    prompt: str = Field(..., min_length=1, max_length=500, description="搜索提示词")
    model_name: Optional[str] = Field(None, description="指定模型名称")
    user_id: Optional[str] = Field(None, description="用户ID（用于用户隔离）")
    limit: int = Field(10, ge=1, le=100, description="返回结果数量限制")
    similarity_threshold: float = Field(0.7, ge=0.0, le=1.0, description="相似度阈值")
    
    class Config:
        from_attributes = True


class ImageSearchResult(BaseModel):
    """图片搜索结果"""
    id: str = Field(..., description="图片ID")
    prompt: str = Field(..., description="生成提示词")
    prompt_hash: Optional[str] = Field(None, description="提示词哈希值")
    model_name: str = Field(..., description="模型名称")
    width: Optional[int] = Field(None, description="图片宽度")
    height: Optional[int] = Field(None, description="图片高度")
    file_size: Optional[int] = Field(None, description="文件大小")
    mime_type: Optional[str] = Field(None, description="MIME类型")
    created_at: Optional[datetime] = Field(None, description="创建时间")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    cos_bucket: Optional[str] = Field(None, description="COS存储桶")
    cos_region: Optional[str] = Field(None, description="COS地域")
    access_url: Optional[str] = Field(None, description="访问URL")
    match_type: str = Field(..., description="匹配类型")
    confidence: float = Field(..., ge=0.0, le=1.0, description="匹配置信度")
    
    class Config:
        from_attributes = True


class ImageSearchResponse(BaseModel):
    """图片搜索响应"""
    success: bool = Field(..., description="搜索是否成功")
    results: list[ImageSearchResult] = Field(..., description="搜索结果列表")
    total: int = Field(..., description="结果总数")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        from_attributes = True


class ImageStatistics(BaseModel):
    """图片统计信息"""
    total_images: int = Field(..., description="总图片数")
    cos_stored: int = Field(..., description="COS存储图片数")
    local_stored: int = Field(..., description="本地存储图片数")
    cos_usage_percentage: float = Field(..., description="COS使用百分比")
    
    class Config:
        from_attributes = True


class ImageStatisticsResponse(BaseModel):
    """图片统计响应"""
    success: bool = Field(..., description="获取是否成功")
    statistics: ImageStatistics = Field(..., description="统计信息")
    error: Optional[str] = Field(None, description="错误信息")
    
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
    storage_type: str = Field(..., description="存储类型：cos或local")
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