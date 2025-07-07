"""
自定义主题数据访问层
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql.functions import count
from sqlalchemy.orm import selectinload

from app.models import CustomTheme
from app.schemas.theme import CustomThemeCreate, CustomThemeUpdate
from app.utils.cuid import generate_cuid
from .base import BaseRepository


class CustomThemeRepository(BaseRepository):
    """自定义主题Repository"""
    
    @property
    def model(self):
        return CustomTheme
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def create_custom_theme(
        self, 
        create_data: CustomThemeCreate, 
        user_id: str
    ) -> CustomTheme:
        """创建自定义主题"""
        db_theme = CustomTheme(
            id=generate_cuid(),
            name=create_data.name,
            description=create_data.description,
            user_id=user_id,
            logo_url=create_data.logo_url,
            is_public=create_data.is_public,
            theme_data=create_data.theme_data
        )
        
        self.db.add(db_theme)
        await self.db.commit()
        await self.db.refresh(db_theme)
        return db_theme
    
    async def get_custom_theme_by_id(self, theme_id: str) -> Optional[CustomTheme]:
        """根据ID获取自定义主题"""
        stmt = (
            select(CustomTheme)
            .where(CustomTheme.id == theme_id)
            .options(selectinload(CustomTheme.user))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_custom_theme(
        self, 
        theme_id: str, 
        update_data: CustomThemeUpdate
    ) -> Optional[CustomTheme]:
        """更新自定义主题"""
        # 构建更新数据
        update_values = {}
        for field, value in update_data.model_dump(exclude_unset=True).items():
            if value is not None:
                update_values[field] = value
        
        if not update_values:
            return await self.get_custom_theme_by_id(theme_id)
        
        stmt = (
            update(CustomTheme)
            .where(CustomTheme.id == theme_id)
            .values(**update_values)
            .returning(CustomTheme)
        )
        
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.scalar_one_or_none()
    
    async def delete_custom_theme(self, theme_id: str) -> bool:
        """删除自定义主题"""
        stmt = delete(CustomTheme).where(CustomTheme.id == theme_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def get_user_custom_themes(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[CustomTheme], int]:
        """获取用户的自定义主题列表"""
        # 构建查询条件
        stmt = (
            select(CustomTheme)
            .where(CustomTheme.user_id == user_id)
            .options(selectinload(CustomTheme.user))
            .order_by(CustomTheme.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(CustomTheme.id)).where(CustomTheme.user_id == user_id)
        
        # 执行查询
        result = await self.db.execute(stmt)
        themes = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(themes), total
    
    async def get_public_custom_themes(
        self,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[CustomTheme], int]:
        """获取公开的自定义主题列表"""
        # 构建查询条件，加载用户关系以获取用户名称
        stmt = (
            select(CustomTheme)
            .where(CustomTheme.is_public == True)
            .options(selectinload(CustomTheme.user))
            .order_by(CustomTheme.updated_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(CustomTheme.id)).where(CustomTheme.is_public == True)
        
        # 执行查询
        result = await self.db.execute(stmt)
        themes = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(themes), total
    
    async def get_user_custom_theme_count(self, user_id: str) -> int:
        """获取用户自定义主题总数"""
        stmt = select(count(CustomTheme.id)).where(CustomTheme.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0 