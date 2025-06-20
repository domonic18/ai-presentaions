"""
演示文稿Repository
负责演示文稿和幻灯片的数据访问逻辑
"""

from typing import List, Optional, Tuple, Union
from uuid import UUID

from sqlalchemy import select, or_
from sqlalchemy.sql.functions import count as func_count
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.presentation import Presentation, Slide
from app.repositories.base import BaseRepository


class PresentationRepository(BaseRepository):
    """演示文稿Repository"""
    
    @property
    def model(self) -> type[Presentation]:
        return Presentation
    
    async def get_by_user_id(
        self, 
        user_id: Union[UUID, str], 
        page: int = 1, 
        size: int = 10,
        search: Optional[str] = None
    ) -> Tuple[List[Presentation], int]:
        """获取用户的演示文稿列表（支持分页和搜索）"""
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        
        # 构建基础查询
        query = select(Presentation).filter(Presentation.user_id == user_id_str)
        count_query = select(func_count()).filter(Presentation.user_id == user_id_str)
        
        # 应用搜索过滤
        if search:
            search_filter = or_(
                Presentation.title.contains(search),
                Presentation.description.contains(search)
            )
            query = query.filter(search_filter)
            count_query = count_query.filter(search_filter)
        
        # 获取总数
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # 应用分页和排序
        offset = (page - 1) * size
        query = query.order_by(Presentation.updated_at.desc()).offset(offset).limit(size)
        
        # 执行查询
        result = await self.db.execute(query)
        presentations = result.scalars().all()
        
        return list(presentations), total
    
    async def get_by_user_and_id(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str]
    ) -> Optional[Presentation]:
        """根据演示文稿ID和用户ID获取演示文稿"""
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        
        query = select(Presentation).filter(
            Presentation.id == presentation_id,
            Presentation.user_id == user_id_str
        )
        
        result = await self.db.execute(query)
        return result.scalars().first()
    
    async def delete_by_user_and_id(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str]
    ) -> bool:
        """删除用户的指定演示文稿"""
        presentation = await self.get_by_user_and_id(presentation_id, user_id)
        
        if not presentation:
            return False
        
        await self.db.delete(presentation)
        await self.db.commit()
        return True


class SlideRepository(BaseRepository):
    """幻灯片Repository"""
    
    @property
    def model(self) -> type[Slide]:
        return Slide
    
    async def get_by_presentation_id(self, presentation_id: str) -> List[Slide]:
        """获取演示文稿的所有幻灯片（按索引排序）"""
        query = select(Slide).filter(
            Slide.presentation_id == presentation_id
        ).order_by(Slide.slide_index)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_by_presentation_and_index(
        self, 
        presentation_id: str, 
        slide_index: int
    ) -> Optional[Slide]:
        """根据演示文稿ID和幻灯片索引获取幻灯片"""
        query = select(Slide).filter(
            Slide.presentation_id == presentation_id,
            Slide.slide_index == slide_index
        )
        
        result = await self.db.execute(query)
        return result.scalars().first() 