"""
生成图片数据访问层
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, desc, update
from sqlalchemy.sql.functions import count

from app.models import GeneratedImage
from app.schemas.image import GeneratedImageCreate
from app.utils.cuid import generate_cuid
from .base import BaseRepository


class GeneratedImageRepository(BaseRepository):
    """生成图片Repository"""
    
    @property
    def model(self):
        return GeneratedImage
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def create_generated_image(
        self, 
        create_data: GeneratedImageCreate, 
        user_id: str
    ) -> GeneratedImage:
        """创建生成图片记录"""
        
        db_image = GeneratedImage(
            id=generate_cuid(),
            user_id=user_id,
            prompt=create_data.prompt,
            image_url=create_data.image_url,
            model_name=create_data.model_name,
            width=create_data.width,
            height=create_data.height,
            local_path=create_data.local_path,
            access_url=create_data.access_url,
            is_local_stored=create_data.is_local_stored,
            file_size=create_data.file_size,
            mime_type=create_data.mime_type
        )
        
        self.db.add(db_image)
        await self.db.commit()
        await self.db.refresh(db_image)
        return db_image
    
    async def get_generated_image_by_id(self, image_id: str) -> Optional[GeneratedImage]:
        """根据ID获取生成图片"""
        stmt = select(GeneratedImage).where(GeneratedImage.id == image_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_generated_image(self, image_id: str, update_data: Dict[str, Any]) -> Optional[GeneratedImage]:
        """更新生成图片记录"""
        stmt = (
            update(GeneratedImage)
            .where(GeneratedImage.id == image_id)
            .values(**update_data)
        )
        
        result = await self.db.execute(stmt)
        await self.db.commit()
        
        if result.rowcount > 0:
            # 返回更新后的记录
            return await self.get_generated_image_by_id(image_id)
        return None
    
    async def delete_generated_image(self, image_id: str) -> bool:
        """删除生成图片记录"""
        stmt = delete(GeneratedImage).where(GeneratedImage.id == image_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def get_user_generated_images(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[GeneratedImage], int]:
        """获取用户的生成图片列表"""
        # 构建查询条件
        stmt = (
            select(GeneratedImage)
            .where(GeneratedImage.user_id == user_id)
            .order_by(desc(GeneratedImage.created_at))
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(GeneratedImage.id)).where(GeneratedImage.user_id == user_id)
        
        # 执行查询
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(images), total
    
    async def get_user_generated_image_count(self, user_id: str) -> int:
        """获取用户生成图片总数"""
        stmt = select(count(GeneratedImage.id)).where(GeneratedImage.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def get_images_by_model(
        self, 
        model_name: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[GeneratedImage], int]:
        """根据模型名称获取生成图片列表"""
        # 构建查询条件
        stmt = (
            select(GeneratedImage)
            .where(GeneratedImage.model_name == model_name)
            .order_by(desc(GeneratedImage.created_at))
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(GeneratedImage.id)).where(GeneratedImage.model_name == model_name)
        
        # 执行查询
        result = await self.db.execute(stmt)
        images = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(images), total 