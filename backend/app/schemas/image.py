"""
基础图片Schema定义
包含图片模型的核心字段定义
"""

from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field


class ImageBase(BaseModel):
    """图片基础字段 - 统一支持生成和上传的图片"""
    image_url: str = Field(..., description="图片URL")
    access_url: Optional[str] = Field(None, description="直接访问URL（用于本地存储）")
    source_type: str = Field("generated", description="图片来源类型: generated, uploaded")
    
    # 文件信息
    width: Optional[int] = Field(None, gt=0, description="图片宽度")
    height: Optional[int] = Field(None, gt=0, description="图片高度")
    file_size: Optional[int] = Field(None, description="文件大小（字节）")
    mime_type: Optional[str] = Field(None, description="MIME类型")
    file_hash: Optional[str] = Field(None, description="文件内容哈希值")
    
    # COS存储相关字段
    cos_key: Optional[str] = Field(None, description="COS对象键")
    cos_bucket: Optional[str] = Field(None, description="COS存储桶名称")
    cos_region: Optional[str] = Field(None, description="COS地域")
    
    # 用户上传图片相关字段
    original_filename: Optional[str] = Field(None, description="原始文件名")
    description: Optional[str] = Field(None, description="图片描述")
    
    # 扩展字段
    tags: Optional[List[Any]] = Field(None, description="图片标签")
    is_public: bool = Field(False, description="是否公开")
    storage_status: str = Field("active", description="存储状态: active, deleted, archived")


class ImageCreate(ImageBase):
    """创建图片请求"""
    prompt: Optional[str] = Field(None, description="生成图片的提示词")
    model_name: Optional[str] = Field(None, description="生成模型名称")


class ImageUpdate(BaseModel):
    """更新图片请求"""
    description: Optional[str] = Field(None, description="图片描述")
    tags: Optional[List[Any]] = Field(None, description="图片标签")
    is_public: Optional[bool] = Field(None, description="是否公开")
    storage_status: Optional[str] = Field(None, description="存储状态")
    original_filename: Optional[str] = Field(None, description="原始文件名")


class ImageResponse(ImageBase):
    """图片响应"""
    id: str = Field(..., description="图片ID")
    user_id: str = Field(..., description="用户ID")
    prompt: Optional[str] = Field(None, description="生成图片的提示词")
    model_name: Optional[str] = Field(None, description="生成模型名称")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True


class ImageListResponse(BaseModel):
    """图片列表响应"""
    items: List[ImageResponse] = Field(..., description="图片列表")
    total: int = Field(..., description="图片总数")
    skip: int = Field(..., description="跳过数量")
    limit: int = Field(..., description="限制数量")
    
    class Config:
        from_attributes = True


class ImageFilters(BaseModel):
    """图片过滤条件"""
    source_type: Optional[str] = Field(None, description="图片来源类型")
    model_name: Optional[str] = Field(None, description="模型名称")
    is_public: Optional[bool] = Field(None, description="是否公开")
    storage_status: Optional[str] = Field(None, description="存储状态") 