"""
图片上传服务 - 处理用户上传图片的业务逻辑
"""

from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, status, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image import Image
from app.repositories.image import ImageRepository
from app.schemas.image import ImageCreate
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger
from app.core.cos import get_storage_path, get_cos_config

logger = get_logger(__name__)


class ImageUploadService:
    """图片上传服务 - 处理用户上传图片的业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.cos_storage = COSStorage()
    
    async def upload_user_image(
        self, 
        file: UploadFile, 
        user_id: str,
        description: Optional[str] = None,
        tags: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        上传用户图片
        
        Args:
            file: 上传的文件对象
            user_id: 用户ID
            description: 图片描述
            tags: 图片标签列表
            
        Returns:
            Dict: 包含上传结果的信息
        """
        try:
            logger.info(
                "开始上传用户图片",
                extra_data={
                    "filename": file.filename,
                    "content_type": file.content_type,
                    "user_id": user_id
                },
                user_id=user_id,
                operation="upload_user_image_start"
            )
            
            # 验证文件类型
            if not self._validate_file_type(file.content_type):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="不支持的文件类型，仅支持图片文件"
                )
            
            # 读取文件内容
            file_content = await file.read()
            
            # 验证文件大小
            if len(file_content) > 10 * 1024 * 1024:  # 10MB限制
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="文件大小超过10MB限制"
                )
            
            # 不再计算文件哈希和检查重复文件，直接上传新文件
            
            # 生成COS存储路径
            cos_config = get_cos_config()
            cos_key = get_storage_path(
                cos_config,
                user_id=user_id,
                date_str=datetime.now().strftime("%Y%m%d"),
                filename=f"uploaded_{datetime.now().strftime('%H%M%S')}_{file.filename}"
            )
            
            # 上传到COS
            try:
                upload_result = await self.cos_storage.upload(
                    data=file_content,
                    key=cos_key,
                    mime_type=file.content_type,
                    metadata={
                        "original_filename": file.filename,
                        "upload_type": "user_upload",
                        "user_id": user_id
                    }
                )
                
            except Exception as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"图片上传失败: {str(e)}"
                )
            
            # 创建图片记录
            create_data = ImageCreate(
                prompt=description or file.filename,
                image_url=upload_result.url,  # 使用COS的公开URL，因为存储桶是公有读
                model_name="user_upload",
                width=None,  # 可以在后续处理中获取
                height=None,
                file_size=len(file_content),
                mime_type=file.content_type,
                cos_key=upload_result.key,
                cos_bucket=upload_result.bucket,
                cos_region=upload_result.region,
                source_type="uploaded",
                original_filename=file.filename,
                description=description,
                tags=tags or []
            )
            
            image = await self.repository.create_image(create_data, user_id)
            
            # 生成预签名访问URL，确保图片可以正常访问
            access_url = await self.generate_presigned_upload_url(
                cos_key=cos_key,
                expires=3600,  # 1小时有效期
                operation="get"
            )
            
            logger.info(
                "用户图片上传成功",
                extra_data={
                    "image_id": image.id,
                    "cos_key": cos_key,
                    "file_size": len(file_content),
                    "original_filename": file.filename,
                    "access_url": access_url
                },
                user_id=user_id,
                operation="upload_user_image_success"
            )
            
            return {
                "success": True,
                "image_id": image.id,
                "url": access_url,  # 返回公开的COS URL
                "reused": False,
                "message": "图片上传成功"
            }
            
        except Exception as e:
            logger.error(
                "用户图片上传失败",
                extra_data={
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                exception=e,
                operation="upload_user_image_failed"
            )
            raise
    
    
    async def generate_presigned_upload_url(
        self, 
        cos_key: str, 
        expires: int = 3600,
        operation: str = "put"
    ) -> str:
        """
        生成预签名上传URL
        
        Args:
            cos_key: COS对象键
            expires: 过期时间（秒）
            operation: 操作类型（put/get）
            
        Returns:
            str: 预签名URL
        """
        return await self.cos_storage.generate_url(cos_key, expires=expires, operation=operation)
    
    async def generate_presigned_upload_url_with_metadata(
        self,
        filename: str,
        content_type: str,
        user_id: str,
        expires: int = 3600
    ) -> Dict[str, Any]:
        """
        生成预签名上传URL（包含元数据信息）
        
        Args:
            filename: 文件名
            content_type: 文件类型
            user_id: 用户ID
            expires: 过期时间（秒）
            
        Returns:
            Dict[str, Any]: 包含预签名URL和相关信息
        """
        try:
            # 生成COS存储路径
            cos_config = get_cos_config()
            cos_key = get_storage_path(
                cos_config,
                user_id=user_id,
                date_str=datetime.now().strftime("%Y%m%d"),
                filename=f"uploaded_{datetime.now().strftime('%H%M%S')}_{filename}"
            )
            
            # 生成预签名上传URL
            upload_url = await self.cos_storage.generate_url(
                cos_key, expires=expires, operation="put"
            )
            
            # 生成预签名访问URL
            access_url = await self.cos_storage.generate_url(
                cos_key, expires=expires, operation="get"
            )
            
            return {
                "success": True,
                "upload_url": upload_url,
                "access_url": access_url,
                "cos_key": cos_key,
                "expires_in": expires,
                "message": "预签名URL生成成功"
            }
            
        except Exception as e:
            return {
                "success": False,
                "upload_url": None,
                "access_url": None,
                "cos_key": None,
                "expires_in": 0,
                "message": f"预签名URL生成失败: {str(e)}"
            }
    
    def _validate_file_type(self, content_type: str) -> bool:
        """验证文件类型是否为支持的图片格式"""
        supported_types = [
            "image/jpeg",
            "image/png", 
            "image/gif",
            "image/webp",
            "image/svg+xml"
        ]
        return content_type in supported_types
    
    
    async def get_upload_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取用户上传统计信息"""
        try:
            stats = await self.repository.get_user_upload_statistics(user_id)
            return {
                "total_uploads": stats.get("total_count", 0),
                "total_size": stats.get("total_size", 0),
                "last_upload": stats.get("last_upload"),
                "file_types": stats.get("file_types", {})
            }
        except Exception as e:
            logger.error(
                "获取上传统计信息失败",
                extra_data={
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                exception=e
            )
            return {
                "total_uploads": 0,
                "total_size": 0,
                "last_upload": None,
                "file_types": {}
            }