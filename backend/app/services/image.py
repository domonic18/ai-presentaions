"""
生成图片业务逻辑层
"""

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
from app.services.image_storage_service import image_storage_service
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeneratedImageService:
    """生成图片服务"""
    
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
            )
    
    async def get_image_by_id(
        self, 
        image_id: str, 
        user_id: str
    ) -> GeneratedImageResponse:
        """根据ID获取生成图片"""
        image = await self.repository.get_generated_image_by_id(image_id)
        
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片不存在"
            )
        
        # 检查访问权限（只有图片所有者可以访问）
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该图片"
            )
        
        return GeneratedImageResponse.model_validate(image)
    
    async def delete_image(self, image_id: str, user_id: str) -> bool:
        """删除生成图片记录"""
        # 检查图片是否存在及权限
        image = await self.repository.get_generated_image_by_id(image_id)
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片不存在"
            )
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除该图片"
            )
        
        # 删除图片记录
        try:
            success = await self.repository.delete_generated_image(image_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="删除图片记录失败"
                )
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除图片记录失败: {str(e)}"
            )
    
    async def get_user_images(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> GeneratedImageListResponse:
        """获取用户的生成图片列表"""
        try:
            images, total = await self.repository.get_user_generated_images(
                user_id, skip, limit
            )
            
            image_responses = [
                GeneratedImageResponse.model_validate(img) for img in images
            ]
            
            return GeneratedImageListResponse(
                images=image_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取图片列表失败: {str(e)}"
            )
    
    async def get_images_by_model(
        self, 
        model_name: str,
        skip: int = 0, 
        limit: int = 10
    ) -> GeneratedImageListResponse:
        """根据模型名称获取图片列表"""
        try:
            images, total = await self.repository.get_images_by_model(
                model_name, skip, limit
            )
            
            image_responses = [
                GeneratedImageResponse.model_validate(img) for img in images
            ]
            
            return GeneratedImageListResponse(
                images=image_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取模型图片列表失败: {str(e)}"
            )
    
    async def get_user_image_count(self, user_id: str) -> int:
        """获取用户生成图片总数"""
        try:
            return await self.repository.get_user_generated_image_count(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取图片统计失败: {str(e)}"
            )
    
    async def generate_image(
        self, 
        request: ImageGenerationRequest, 
        user_id: str
    ) -> Dict[str, Any]:
        """
        生成图片 - 使用真正的AI生成服务
        
        Args:
            request: 图像生成请求
            user_id: 用户ID
            
        Returns:
            Dict[str, Any]: 生成结果，包含success、image等字段
        """
        logger.info(
            message="开始生成图像",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "width": request.width,
                "height": request.height
            },
            user_id=user_id,
            operation="generate_image"
        )
        
        try:
            # 使用AI图像生成器
            size = f"{request.width}x{request.height}" if request.width and request.height else None
            image_url = await self.image_generator.generate_image(
                image_prompt=request.prompt,
                model_name=request.model_name,
                quality=request.style,  # 使用style作为quality
                size=size,
                theme_prompt=None  # image schema中没有theme_prompt字段
            )
            
            if not image_url:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="图像生成失败：未返回有效的图像URL"
                )
            
            # 创建图片记录
            create_data = GeneratedImageCreate(
                prompt=request.prompt,
                image_url=image_url,
                model_name=request.model_name or "default",
                width=request.width,
                height=request.height
            )
            
            # 保存到数据库（先保存原始URL）
            saved_image = await self.create_generated_image(create_data, user_id)
            
            # 异步下载并存储图片到本地
            try:
                storage_result = await image_storage_service.download_and_store_image(
                    image_url=image_url,
                    presentation_id=f"image_{saved_image.id}",  # 使用图片ID作为演示文稿ID
                    slide_id=None,
                    image_type="generated"
                )
                
                if storage_result:
                    # 更新数据库记录，添加本地存储信息
                    update_data = {
                        "local_path": storage_result["local_path"],
                        "access_url": storage_result["access_url"],
                        "is_local_stored": True,
                        "file_size": storage_result["file_size"],
                        "mime_type": storage_result["mime_type"]
                    }
                    
                    # 更新图片记录
                    await self.repository.update_generated_image(saved_image.id, update_data)
                    
                    logger.info(
                        "图片本地化存储成功",
                        extra_data={
                            "image_id": saved_image.id,
                            "local_path": storage_result["local_path"],
                            "file_size": storage_result["file_size"]
                        },
                        user_id=user_id
                    )
                else:
                    logger.warning(
                        "图片本地化存储失败，仍使用原始URL",
                        extra_data={"image_id": saved_image.id, "original_url": image_url},
                        user_id=user_id
                    )
            except Exception as e:
                logger.error(
                    "图片本地化存储异常",
                    extra_data={"image_id": saved_image.id, "error": str(e)},
                    exception=e,
                    user_id=user_id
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
            
        except Exception as e:
            logger.error(
                message="图像生成失败",
                operation="generate_image_error",
                exception=e,
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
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
            ) 