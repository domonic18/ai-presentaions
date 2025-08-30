"""
图片上传相关Schema定义
"""

from typing import Optional, List, Any
from pydantic import BaseModel, Field


class ImageUploadRequest(BaseModel):
    """图片上传请求"""
    filename: str = Field(..., description="原始文件名")
    description: Optional[str] = Field(None, description="图片描述")
    tags: Optional[List[Any]] = Field(None, description="图片标签")
    is_public: bool = Field(False, description="是否公开")
    
    class Config:
        from_attributes = True


class ImageUploadResponse(BaseModel):
    """图片上传响应"""
    success: bool = Field(..., description="上传是否成功")
    image_id: Optional[str] = Field(None, description="图片ID")
    image_url: Optional[str] = Field(None, description="图片访问URL")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    message: str = Field(..., description="响应消息")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        from_attributes = True


class PresignedUrlRequest(BaseModel):
    """预签名URL请求"""
    filename: str = Field(..., description="文件名")
    content_type: str = Field(..., description="文件类型")
    
    class Config:
        from_attributes = True


class PresignedUrlResponse(BaseModel):
    """预签名URL响应"""
    success: bool = Field(..., description="生成是否成功")
    upload_url: Optional[str] = Field(None, description="上传URL")
    download_url: Optional[str] = Field(None, description="下载URL")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    expires_at: Optional[str] = Field(None, description="过期时间")
    message: str = Field(..., description="响应消息")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        from_attributes = True


class BatchUploadItem(BaseModel):
    """批量上传单个文件结果"""
    filename: str = Field(..., description="文件名")
    success: bool = Field(..., description="上传是否成功")
    image_id: Optional[str] = Field(None, description="图片ID")
    image_url: Optional[str] = Field(None, description="图片访问URL")
    cos_key: Optional[str] = Field(None, description="COS对象键")
    message: str = Field(..., description="响应消息")
    error_details: Optional[dict] = Field(None, description="错误详情")
    
    class Config:
        from_attributes = True


class BatchUploadResponse(BaseModel):
    """批量上传响应"""
    success: bool = Field(..., description="批量上传是否整体成功")
    message: str = Field(..., description="响应消息")
    total_files: int = Field(..., description="总文件数")
    successful_uploads: int = Field(..., description="成功上传数量")
    failed_uploads: int = Field(..., description="失败上传数量")
    results: List[BatchUploadItem] = Field(..., description="详细结果列表")
    
    class Config:
        from_attributes = True