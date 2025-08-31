"""
基础图片处理器
处理图片的CRUD操作，提供统一的错误处理和日志记录
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.image.management_service import ManagementService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper
from app.schemas.common import ErrorResponse, ErrorCode
from app.schemas.image import ImageResponse, ImageListResponse


class ManagementHandler:
    """基础图片处理器 - 处理图片的CRUD操作，提供统一的错误处理和日志记录"""
    
    def __init__(self, db: AsyncSession):
        """
        初始化处理器
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.image_service = ManagementService(db)
    
    async def handle_list_images(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        处理获取图片列表请求
        
        Args:
            user_id: 用户ID
            skip: 跳过的记录数
            limit: 返回的记录数
            
        Returns:
            Dict[str, Any]: 图片列表结果
        """
        start_time = datetime.now()
        
        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="获取图片列表",
                user_id=user_id,
                extra_data={
                    "skip": skip,
                    "limit": limit
                }
            )
            
            # 获取图片列表（使用COS URL）
            result = await self.image_service.list_images_with_cos_urls(
                user_id=user_id,
                skip=skip,
                limit=limit
            )
            
            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="获取图片列表",
                user_id=user_id,
                start_time=start_time,
                result_data={
                    "total": result.total,
                    "returned": len(result.items),
                    "skip": skip,
                    "limit": limit
                }
            )
            
            return {
                "items": [item.model_dump() for item in result.items],
                "pagination": {
                    "total": result.total,
                    "skip": skip,
                    "limit": limit,
                    "has_next": skip + limit < result.total,
                    "has_prev": skip > 0
                }
            }
            
        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="获取图片列表",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={"skip": skip, "limit": limit}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取图片列表",
                user_id=user_id,
                extra_data={"skip": skip, "limit": limit},
                start_time=start_time
            )
    
    async def handle_get_image_access_url(
        self,
        image_id: str,
        user_id: str,
        expires: int = 3600
    ) -> Dict[str, Any]:
        """
        处理获取图片访问URL请求
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            expires: URL有效期（秒）
            
        Returns:
            Dict[str, Any]: 图片访问URL信息
        """
        start_time = datetime.now()
        
        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="获取图片访问URL",
                user_id=user_id,
                extra_data={
                    "image_id": image_id,
                    "expires": expires
                }
            )
            
            # 获取图片信息（使用COS URL）
            image_response = await self.image_service.get_image_with_cos_url(image_id, user_id)
            if not image_response:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        message="图片不存在",
                        error_code=ErrorCode.IMAGE_NOT_FOUND,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )
            
            # 生成访问URL
            access_url = None
            storage_type = "cos_public"
            expires_at = None
            
            if image_response.image_url and image_response.image_url.strip():
                # 优先使用公开的COS URL（公有读存储桶）
                access_url = image_response.image_url
                storage_type = "cos_public"
            elif image_response.cos_key:
                # 如果image_url为空但有cos_key，生成预签名URL（备用方案）
                cos_service = self.image_service.cos_storage
                access_url = await cos_service.generate_url(image_response.cos_key, expires=expires)
                storage_type = "cos_presigned"
                expires_at = datetime.now().replace(microsecond=0) + timedelta(seconds=expires)
            else:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        message="图片文件不可访问",
                        error_code=ErrorCode.IMAGE_NOT_FOUND,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )
            
            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="获取图片访问URL",
                user_id=user_id,
                start_time=start_time,
                result_data={
                    "image_id": image_id,
                    "storage_type": storage_type,
                    "expires_at": expires_at.isoformat() if expires_at else None
                }
            )
            
            return {
                "image_id": image_id,
                "url": access_url,
                "storage_type": storage_type,
                "expires_at": expires_at.isoformat() if expires_at else None,
                "cos_key": image_response.cos_key
            }
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="获取图片访问URL",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={"image_id": image_id, "expires": expires}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取图片访问URL",
                user_id=user_id,
                extra_data={"image_id": image_id, "expires": expires},
                start_time=start_time
            )
    
    async def handle_get_image_detail(
        self,
        image_id: str,
        user_id: str
    ) -> ImageResponse:
        """
        处理获取图片详情请求
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            
        Returns:
            ImageResponse: 图片详情
        """
        start_time = datetime.now()
        
        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="获取图片详情",
                user_id=user_id,
                extra_data={"image_id": image_id}
            )
            
            # 获取图片信息（使用COS URL）
            image_response = await self.image_service.get_image_with_cos_url(image_id, user_id)
            
            if not image_response:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        message="图片不存在",
                        error_code=ErrorCode.IMAGE_NOT_FOUND,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )
            
            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="获取图片详情",
                user_id=user_id,
                start_time=start_time,
                result_data={
                    "image_id": image_id,
                    "prompt": image_response.prompt[:50] if image_response.prompt else None
                }
            )
            
            return image_response
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="获取图片详情",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={"image_id": image_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取图片详情",
                user_id=user_id,
                extra_data={"image_id": image_id},
                start_time=start_time
            )
    
    async def handle_delete_image(
        self,
        image_id: str,
        user_id: str
    ) -> bool:
        """
        处理删除图片请求
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
        """
        start_time = datetime.now()
        
        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="删除图片",
                user_id=user_id,
                extra_data={"image_id": image_id}
            )
            
            # 首先获取图片信息以验证所有权
            image_response = await self.image_service.get_image_with_cos_url(image_id, user_id)
            
            if not image_response:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        message="图片不存在",
                        error_code=ErrorCode.IMAGE_NOT_FOUND,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )
            
            # 删除图片（包括COS存储和数据库记录）
            success = await self.image_service.delete_image(image_id, user_id)
            
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=ErrorResponse(
                        message="删除图片失败",
                        error_code=ErrorCode.INTERNAL_ERROR,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )
            
            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="删除图片",
                user_id=user_id,
                start_time=start_time,
                result_data={"image_id": image_id}
            )
            
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="删除图片",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={"image_id": image_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="删除图片",
                user_id=user_id,
                extra_data={"image_id": image_id},
                start_time=start_time
            )