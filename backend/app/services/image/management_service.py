"""
基础图片服务 - 实现图片的CRUD基础操作
"""

from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image import Image
from app.repositories.image import ImageRepository
from app.schemas.image import ImageCreate, ImageUpdate, ImageResponse
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

logger = get_logger(__name__)


class ManagementService:
    """基础图片服务 - 实现图片的CRUD基础操作"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.cos_storage = COSStorage()
    
    async def create_image(self, create_data: ImageCreate, user_id: str) -> Image:
        """创建图片记录"""
        try:
            image = await self.repository.create_image(create_data, user_id)
            return image
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建图片记录失败: {str(e)}"
            ) from e
    
    async def get_image(self, image_id: str, user_id: str) -> Optional[Image]:
        """获取图片详情"""
        image = await self.repository.get_image_by_id(image_id)
        if not image:
            return None
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此图片"
            )
        
        return image
    
    async def list_images(
        self, 
        user_id: str, 
        skip: int = 0,
        limit: int = 20
    ) -> tuple[List[Image], int]:
        """获取图片列表"""
        try:
            images, total = await self.repository.get_user_images(
                user_id, skip, limit
            )
            return images, total
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取图片列表失败: {str(e)}"
            ) from e
    
    async def update_image(
        self, 
        image_id: str, 
        user_id: str, 
        update_data: ImageUpdate
    ) -> Optional[Image]:
        """更新图片信息"""
        # 先检查图片是否存在且属于用户
        image = await self.get_image(image_id, user_id)
        if not image:
            return None
        
        try:
            updated_image = await self.repository.update_image(image_id, update_data)
            return updated_image
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新图片失败: {str(e)}"
            ) from e
    
    async def delete_image(self, image_id: str, user_id: str) -> bool:
        """删除图片"""
        # 先检查图片是否存在且属于用户
        image = await self.get_image(image_id, user_id)
        if not image:
            return False
        
        try:
            # 如果图片存储在COS，先删除COS对象
            if image.cos_key:
                await self.cos_storage.delete_image(image.cos_key)
                logger.info(
                    message="删除COS图片对象",
                    extra_data={"cos_key": image.cos_key},
                    user_id=user_id,
                    operation="delete_cos_image"
                )
            
            return await self.repository.delete_image(image_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除图片失败: {str(e)}"
            ) from e
    
    async def get_image_url(
        self, 
        image_id: str, 
        user_id: str, 
        expires: int = 3600
    ) -> Optional[str]:
        """获取图片访问URL"""
        image = await self.get_image(image_id, user_id)
        if not image:
            return None
        
        if image.cos_key:
            # COS存储图片，生成预签名URL
            return await self.cos_storage.generate_url(image.cos_key, expires=expires)
        else:
            return None
    
    async def count_images(
        self, 
        user_id: str
    ) -> int:
        """统计图片数量"""
        try:
            count = await self.repository.count_user_images(user_id)
            return count
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"统计图片数量失败: {str(e)}"
            ) from e

    async def get_image_with_cos_url(self, image_id: str, user_id: str):
        """获取图片详情，并处理URL（优先使用COS URL）"""
        from app.schemas.image import ImageResponse
        image = await self.get_image(image_id, user_id)
        if not image:
            return None
        
        img_dict = image.to_dict()
        # 如果有COS存储，生成预签名URL
        if image.cos_key:
            try:
                # 生成预签名URL，有效期1小时
                img_dict['image_url'] = await self.cos_storage.generate_url(image.cos_key, expires=3600)
            except Exception as e:
                logger.warning(f"生成预签名URL失败: {str(e)}", extra_data={"cos_key": image.cos_key})
                # 如果生成预签名URL失败，保持原始URL
                from app.core.cos import get_cos_config
                config = get_cos_config()
                img_dict['image_url'] = f"https://{config.bucket}.cos.{config.region}.myqcloud.com/{image.cos_key}"
        
        return ImageResponse.model_validate(img_dict)
    
    async def list_images_with_cos_urls(self, user_id: str, skip: int = 0, limit: int = 20):
        """获取图片列表，并处理URL（优先使用COS URL）"""
        from app.schemas.image import ImageListResponse, ImageResponse
        images, total = await self.list_images(user_id, skip, limit)
        
        # 处理图片URL，优先使用COS URL
        processed_images = []
        for img in images:
            img_dict = img.to_dict()
            # 如果有COS存储，生成预签名URL
            if img.cos_key:
                try:
                    # 生成预签名URL，有效期1小时
                    img_dict['image_url'] = await self.cos_storage.generate_url(img.cos_key, expires=3600)
                except Exception as e:
                    logger.warning(f"生成预签名URL失败: {str(e)}", extra_data={"cos_key": img.cos_key})
                    # 如果生成预签名URL失败，保持原始URL
                    from app.core.cos import get_cos_config
                    config = get_cos_config()
                    img_dict['image_url'] = f"https://{config.bucket}.cos.{config.region}.myqcloud.com/{img.cos_key}"
            processed_images.append(ImageResponse.model_validate(img_dict))
        
        return ImageListResponse(
            items=processed_images,
            total=total,
            skip=skip,
            limit=limit
        )