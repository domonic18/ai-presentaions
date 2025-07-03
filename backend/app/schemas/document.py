"""
基础文档Schema定义
"""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

from app.models.document import DocumentType


class BaseDocumentBase(BaseModel):
    """基础文档基础字段"""
    title: str = Field(..., min_length=1, max_length=255, description="文档标题")
    type: DocumentType = Field(..., description="文档类型")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: bool = Field(False, description="是否公开")
    document_type: str = Field(..., description="文档类型字符串")


class BaseDocumentCreate(BaseDocumentBase):
    """创建基础文档请求"""
    pass


class BaseDocumentUpdate(BaseModel):
    """更新基础文档请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="文档标题")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    is_public: Optional[bool] = Field(None, description="是否公开")


class BaseDocumentResponse(BaseDocumentBase):
    """基础文档响应"""
    id: str = Field(..., description="文档ID")
    user_id: str = Field(..., description="用户ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


class BaseDocumentListResponse(BaseModel):
    """基础文档列表响应"""
    documents: list[BaseDocumentResponse] = Field(..., description="文档列表")
    total: int = Field(..., description="文档总数")
    
    class Config:
        from_attributes = True 