"""
收藏文档Schema定义
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

from .document import BaseDocumentResponse


class FavoriteDocumentBase(BaseModel):
    """收藏文档基础字段"""
    document_id: str = Field(..., description="文档ID")


class FavoriteDocumentCreate(FavoriteDocumentBase):
    """创建收藏文档请求"""
    pass


class FavoriteDocumentResponse(BaseModel):
    """收藏文档响应"""
    id: str = Field(..., description="收藏记录ID")
    document_id: str = Field(..., description="文档ID")
    user_id: str = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="收藏时间")
    
    # 关联的文档信息
    document: Optional[BaseDocumentResponse] = Field(None, description="文档信息")
    
    class Config:
        from_attributes = True


class FavoriteDocumentListResponse(BaseModel):
    """收藏文档列表响应"""
    favorites: list[FavoriteDocumentResponse] = Field(..., description="收藏列表")
    total: int = Field(..., description="收藏总数")
    
    class Config:
        from_attributes = True


class FavoriteStatusResponse(BaseModel):
    """收藏状态响应"""
    is_favorited: bool = Field(..., description="是否已收藏")
    
    class Config:
        from_attributes = True 