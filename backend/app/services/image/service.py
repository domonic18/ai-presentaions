"""
生成图片业务逻辑层
重构后的简洁版本，专注于核心业务逻辑
"""

import asyncio
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import GeneratedImage
from app.repositories.image import GeneratedImageRepository
from app.schemas.image import (
    GeneratedImageCreate, 
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest
)
from app.services.ai.generators.image_generator import ImageGenerator
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeneratedImageService:
    """生成图片服务 - 重构版本"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = GeneratedImageRepository(db)
        self.image_generator = ImageGenerator()
    
    async def create_generated_image(
        self, 
        create_data: GeneratedImageCreate, 
        user_id: str
    ) -> GeneratedImageResponse:
        """创建生成图片记录"""
        try:
            image = await self.repository.create_generated_image(create_data, user_id)
            return GeneratedImageResponse.model_validate(image)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建图片记录失败: {str(e)}"
            ) from e
    
    async def get_generated_image_by_id(
        self, 
        image_id: str, 
        user_id: str
    ) -> Optional[GeneratedImageResponse]:
        """获取生成图片"""
        image = await self.repository.get_generated_image_by_id(image_id)
        if not image:
            return None
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此图片"
            )
        
        return GeneratedImageResponse.model_validate(image)
    
    async def list_generated_images(
        self, 
        user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> GeneratedImageListResponse:
        """获取用户的生成图片列表"""
        try:
            images, total = await self.repository.get_user_generated_images(
                user_id, skip, limit
            )
            
            image_responses = [
                GeneratedImageResponse.model_validate(image) 
                for image in images
            ]
            
            return GeneratedImageListResponse(
                items=image_responses,
                total=total,
                skip=skip,
                limit=limit
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取图片列表失败: {str(e)}"
            ) from e
    
    async def delete_generated_image(
        self, 
        image_id: str, 
        user_id: str
    ) -> bool:
        """删除生成图片"""
        # 先检查图片是否存在且属于用户
        image = await self.repository.get_generated_image_by_id(image_id)
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片不存在"
            )
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此图片"
            )
        
        try:
            return await self.repository.delete_generated_image(image_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除图片失败: {str(e)}"
            ) from e
    
    async def generate_image(
        self, 
        request: ImageGenerationRequest, 
        user_id: str
    ) -> Dict[str, Any]:
        """生成图片 - 集成存储服务"""
        try:
            logger.info(
                message="开始生成图片",
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
                },
                user_id=user_id,
                operation="generate_image_start"
            )
            
            # 调用AI生成器生成图片
            image_url = await self.image_generator.generate_image(
                image_prompt=request.prompt,
                model_name=request.model_name,
                **request.model_dump(exclude={"prompt", "model_name"})
            )
            
            if not image_url:
                logger.error(
                    message="图片生成失败，未获得有效的图片URL",
                    extra_data={
                        "prompt": request.prompt[:100],
                        "model": request.model_name
                    },
                    user_id=user_id,
                    operation="generate_image_no_url"
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="图片生成失败，未获得有效的图片URL"
                )
            
            # 创建数据库记录
            try:
                create_data = GeneratedImageCreate(
                    prompt=request.prompt,
                    image_url=image_url,
                    model_name=request.model_name
                )
                
                # 保存到数据库（先保存原始URL）
                saved_image = await self.create_generated_image(create_data, user_id)
                
                # 异步下载并存储图片到本地
                asyncio.create_task(
                    self._store_image_locally(saved_image.id, image_url)
                )
                
                # 返回标准格式的结果
                result = {
                    "success": True,
                    "image": {
                        "url": image_url,
                        "id": saved_image.id,
                        "prompt": request.prompt
                    }
                }
                
                logger.info(
                    message="图像生成成功",
                    extra_data={
                        "image_id": saved_image.id,
                        "url": image_url[:100] if image_url else ""
                    },
                    user_id=user_id,
                    operation="generate_image_success"
                )
                
                return result
            except Exception as db_error:
                # 数据库操作失败，但图片生成成功
                logger.error(
                    message="图片生成成功但数据库保存失败",
                    extra_data={
                        "error": str(db_error),
                        "url": image_url[:100]
                    },
                    user_id=user_id,
                    operation="generate_image_db_error",
                    exception=db_error
                )
                
                # 返回部分成功结果
                return {
                    "success": True,
                    "image": {
                        "url": image_url,
                        "prompt": request.prompt
                    },
                    "warning": "图片已生成但未能保存到数据库"
                }
            
        except Exception as e:
            logger.error(
                message="图像生成失败",
                operation="generate_image_error",
                exception=e,
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id
            )
            
            # 如果是HTTPException，直接抛出
            if isinstance(e, HTTPException):
                raise e
            
            # 其他异常包装为HTTPException
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"生成图片失败: {str(e)}"
            ) from e
    
    async def _store_image_locally(self, image_id: str, image_url: str):
        """异步存储图片到本地"""
        try:
            from .storage import ImageStorageService
            storage_service = ImageStorageService()
            
            # 下载并存储图片
            storage_result = await storage_service.download_and_store_image(
                image_url=image_url,
                presentation_id=f"image_{image_id}",
                slide_id=None,
                image_type="generated"
            )
            
            if 'local_path' in storage_result and 'access_url' in storage_result:
                # 更新数据库记录
                update_data = {
                    'local_path': storage_result['local_path'],
                    'access_url': storage_result['access_url'],
                    'is_local_stored': True
                }
                
                await self.repository.update_generated_image(image_id, update_data)
                
                logger.info(
                    f"图片本地存储成功: {image_id}",
                    extra_data={
                        "image_id": image_id,
                        "local_path": storage_result['local_path'],
                        "access_url": storage_result['access_url']
                    }
                )
            else:
                logger.warning(f"图片本地存储失败: {image_id}")
                
        except Exception as e:
            logger.error(f"异步存储图片失败: {e}") 