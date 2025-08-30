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


class BaseImageService:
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
            return self.cos_storage.generate_presigned_url(image.cos_key, expires=expires)
        elif image.access_url:
            # 本地存储图片
            return image.access_url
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

    # 兼容性方法 - 为保持向后兼容
    async def get_generated_image_by_id(self, image_id: str, user_id: str) -> Optional[Image]:
        """向后兼容的方法名"""
        return await self.get_image(image_id, user_id)
    
    async def list_generated_images(self, user_id: str, skip: int = 0, limit: int = 20):
        """向后兼容的方法名，返回带分页信息的结果"""
        from app.schemas.image import ImageListResponse
        images, total = await self.list_images(user_id, skip, limit)
        return ImageListResponse(
            items=[ImageResponse.model_validate(img) for img in images],
            total=total,
            skip=skip,
            limit=limit
        )
    
    async def delete_generated_image(self, image_id: str, user_id: str) -> bool:
        """向后兼容的方法名"""
        return await self.delete_image(image_id, user_id)