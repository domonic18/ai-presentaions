"""
生成图片业务逻辑层
"""

from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import GeneratedImage
from app.repositories.generated_image import GeneratedImageRepository
from app.schemas.generated_image import (
    GeneratedImageCreate, 
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest
)


class GeneratedImageService:
    """生成图片服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = GeneratedImageRepository(db)
    
    async def create_generated_image(
        self, 
        create_data: GeneratedImageCreate, 
        user_id: UUID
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
        user_id: UUID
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
    
    async def delete_image(self, image_id: str, user_id: UUID) -> bool:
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
        user_id: UUID,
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
    
    async def get_user_image_count(self, user_id: UUID) -> int:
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
        user_id: UUID
    ) -> GeneratedImageResponse:
        """生成图片（集成AI生成功能）"""
        # TODO: 集成实际的AI图片生成服务
        # 这里应该调用AI服务生成图片，然后保存结果
        
        try:
            # 模拟生成图片的过程
            # 实际实现时，这里应该调用AI服务API
            generated_url = f"https://example.com/generated_image_{request.prompt[:10]}.png"
            
            # 创建图片记录
            create_data = GeneratedImageCreate(
                prompt=request.prompt,
                image_url=generated_url,
                model_name=request.model_name or "default",
                width=request.width,
                height=request.height
            )
            
            return await self.create_generated_image(create_data, user_id)
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"生成图片失败: {str(e)}"
            ) 