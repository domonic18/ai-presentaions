"""
幻灯片服务模块
包含幻灯片相关的业务逻辑
"""

from typing import List, Optional, Tuple, Union
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.presentation import Presentation, Slide
from app.repositories.presentation import PresentationRepository, SlideRepository


class PresentationService:
    """幻灯片演示文稿服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.presentation_repo = PresentationRepository(db)
        self.slide_repo = SlideRepository(db)
    
    async def get_by_id(self, presentation_id: str) -> Optional[Presentation]:
        """根据ID获取演示文稿"""
        return await self.presentation_repo.get_by_id(presentation_id)
    
    async def get_presentation_with_slides(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str]
    ) -> Optional[Tuple[Presentation, List[Slide]]]:
        """获取演示文稿详情及其所有幻灯片（带权限检查）"""
        # 检查演示文稿是否存在且属于该用户
        presentation = await self.presentation_repo.get_by_user_and_id(
            presentation_id, user_id
        )
        
        if not presentation:
            return None
        
        # 获取幻灯片列表
        slides = await self.slide_repo.get_by_presentation_id(presentation_id)
        
        return presentation, slides
    
    async def get_user_presentations(
        self, 
        user_id: Union[UUID, str], 
        page: int = 1, 
        size: int = 10,
        search: Optional[str] = None
    ) -> Tuple[List[Presentation], int]:
        """获取用户的演示文稿列表"""
        return await self.presentation_repo.get_by_user_id(
            user_id=user_id,
            page=page,
            size=size,
            search=search
        )
    
    async def create_presentation(
        self, 
        user_id: Union[UUID, str],
        title: str,
        description: str = "",
        theme_id: Optional[str] = None
    ) -> Presentation:
        """创建新的演示文稿"""
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        presentation_id = str(uuid4())
        
        return await self.presentation_repo.create(
            id=presentation_id,
            title=title,
            description=description,
            theme_id=theme_id,
            user_id=user_id_str
        )
    
    async def update_presentation(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str],
        title: Optional[str] = None,
        description: Optional[str] = None,
        theme_id: Optional[str] = None
    ) -> Optional[Presentation]:
        """更新演示文稿"""
        # 先检查权限：演示文稿是否属于该用户
        presentation = await self.presentation_repo.get_by_user_and_id(
            presentation_id, user_id
        )
        
        if not presentation:
            return None
        
        # 构建更新数据
        update_data = {}
        if title is not None:
            update_data['title'] = title
        if description is not None:
            update_data['description'] = description
        if theme_id is not None:
            update_data['theme_id'] = theme_id
        
        if not update_data:
            return presentation
        
        return await self.presentation_repo.update(presentation_id, **update_data)
    
    async def delete_presentation(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str]
    ) -> bool:
        """删除演示文稿"""
        return await self.presentation_repo.delete_by_user_and_id(
            presentation_id, user_id
        )
    
    async def get_slides(self, presentation_id: str) -> List[Slide]:
        """获取演示文稿的所有幻灯片"""
        return await self.slide_repo.get_by_presentation_id(presentation_id)

    # =============================================================================
    # 幻灯片编辑相关方法
    # =============================================================================
    
    async def get_presentation(self, presentation_id: str, user_id: Union[UUID, str]) -> Optional[Presentation]:
        """获取演示文稿（带权限检查）"""
        return await self.presentation_repo.get_by_user_and_id(presentation_id, user_id)
    
    async def get_slide_with_permission(self, slide_id: str, user_id: Union[UUID, str]) -> Optional[Slide]:
        """获取幻灯片并验证用户权限"""
        slide = await self.slide_repo.get_by_id(slide_id)
        if not slide:
            return None
        
        # 验证用户是否拥有该幻灯片所属的演示文稿
        presentation = await self.presentation_repo.get_by_user_and_id(
            str(slide.presentation_id), user_id
        )
        
        if not presentation:
            return None
        
        return slide
    
    async def create_slide(
        self,
        presentation_id: str,
        slide_index: int,
        layout_type: int = 1,
        content: Optional[dict] = None,
        styles: Optional[dict] = None
    ) -> Slide:
        """创建新的幻灯片"""
        slide_id = str(uuid4())
        
        return await self.slide_repo.create(
            id=slide_id,
            presentation_id=presentation_id,
            slide_index=slide_index,
            layout_type=layout_type,
            content=content or {},
            styles=styles or {}
        )
    
    async def update_slide(
        self,
        slide_id: str,
        content: Optional[dict] = None,
        styles: Optional[dict] = None,
        layout_type: Optional[int] = None
    ) -> Optional[Slide]:
        """更新幻灯片内容"""
        # 构建更新数据
        update_data = {}
        if content is not None:
            update_data['content'] = content
        if styles is not None:
            update_data['styles'] = styles
        if layout_type is not None:
            update_data['layout_type'] = layout_type
        
        if not update_data:
            # 如果没有要更新的数据，返回原始幻灯片
            return await self.slide_repo.get_by_id(slide_id)
        
        return await self.slide_repo.update(slide_id, **update_data)
    
    async def delete_slide(self, slide_id: str) -> bool:
        """删除幻灯片"""
        return await self.slide_repo.delete(slide_id)
    
    async def update_slides_batch(
        self,
        presentation_id: str,
        slides_data: List[dict]
    ) -> List[Slide]:
        """批量更新幻灯片（主要用于重新排序）"""
        updated_slides = []
        
        for slide_data in slides_data:
            slide_id = slide_data.get('id')
            if not slide_id:
                continue
            
            # 构建更新数据
            update_data = {
                'slide_index': slide_data.get('slide_index')
            }
            
            if slide_data.get('layout_type') is not None:
                update_data['layout_type'] = slide_data['layout_type']
            if slide_data.get('content') is not None:
                update_data['content'] = slide_data['content']
            if slide_data.get('styles') is not None:
                update_data['styles'] = slide_data['styles']
            
            # 只有当slide_index存在时才更新
            if update_data['slide_index'] is not None:
                updated_slide = await self.slide_repo.update(slide_id, **update_data)
                if updated_slide:
                    updated_slides.append(updated_slide)
        
        return updated_slides


 