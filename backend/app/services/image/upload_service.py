"""
图片上传服务 - 处理用户上传图片的业务逻辑
"""

import hashlib
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, status, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image import Image
from app.repositories.image import ImageRepository
from app.schemas.image import ImageCreate
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger
from app.core.cos import get_storage_path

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
            
            # 生成文件哈希
            file_hash = hashlib.sha256(file_content).hexdigest()
            
            # 检查是否已存在相同文件
            existing_image = await self.repository.get_image_by_hash(file_hash, user_id)
            if existing_image:
                logger.info(
                    "找到重复图片，直接返回",
                    extra_data={
                        "image_id": existing_image.id,
                        "file_hash": file_hash
                    },
                    user_id=user_id,
                    operation="upload_user_image_duplicate"
                )
                
                # 生成访问URL
                access_url = self._generate_image_url(existing_image)
                
                return {
                    "success": True,
                    "image_id": existing_image.id,
                    "url": access_url,
                    "reused": True,
                    "message": "图片已存在，直接复用"
                }
            
            # 生成COS存储路径
            from app.core.cos import get_cos_config
            cos_config = get_cos_config()
            cos_key = get_storage_path(
                cos_config,
                user_id=user_id,
                date_str=datetime.now().strftime("%Y%m%d"),
                filename=f"uploaded_{file_hash[:16]}_{file.filename}"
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
                        "user_id": user_id,
                        "file_hash": file_hash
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
                image_url="",  # 对于上传图片，不使用原始URL
                model_name="user_upload",
                width=None,  # 可以在后续处理中获取
                height=None,
                file_size=len(file_content),
                mime_type=file.content_type,
                file_hash=file_hash,
                cos_key=upload_result.key,
                cos_bucket=upload_result.bucket,
                cos_region=upload_result.region,
                source_type="uploaded",
                original_filename=file.filename,
                description=description,
                tags=tags or []
            )
            
            image = await self.repository.create_image(create_data, user_id)
            
            # 生成访问URL
            access_url = self.cos_storage.generate_presigned_url(cos_key)
            
            logger.info(
                "用户图片上传成功",
                extra_data={
                    "image_id": image.id,
                    "cos_key": cos_key,
                    "file_size": len(file_content),
                    "original_filename": file.filename
                },
                user_id=user_id,
                operation="upload_user_image_success"
            )
            
            return {
                "success": True,
                "image_id": image.id,
                "url": access_url,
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
    
    
    def generate_presigned_upload_url(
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
        return self.cos_storage.generate_presigned_url(cos_key, expires=expires, operation=operation)
    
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
    
    def _generate_image_url(self, image: Image) -> str:
        """生成图片访问URL"""
        if image.cos_key:
            return self.cos_storage.generate_presigned_url(image.cos_key)
        elif image.access_url:
            return image.access_url
        else:
            return ""
    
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