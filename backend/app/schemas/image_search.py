"""
图片搜索相关Schema定义
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ImageSearchRequest(BaseModel):
    """图片搜索请求"""
    prompt: str = Field(..., min_length=1, max_length=500, description="搜索提示词")
    model_name: Optional[str] = Field(None, description="指定模型名称")
    user_id: Optional[str] = Field(None, description="用户ID（用于用户隔离）")
    limit: int = Field(10, ge=1, le=100, description="返回结果数量限制")
    match_threshold: int = Field(70, ge=50, le=100, description="匹配精度阈值（百分比，适用于所有搜索类型）")
    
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
    url: Optional[str] = Field(None, description="图片访问URL")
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
    total_usage_percentage: float = Field(..., description="总使用百分比")
    
    class Config:
        from_attributes = True


class ImageStatisticsResponse(BaseModel):
    """图片统计响应"""
    success: bool = Field(..., description="获取是否成功")
    statistics: ImageStatistics = Field(..., description="统计信息")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        from_attributes = True