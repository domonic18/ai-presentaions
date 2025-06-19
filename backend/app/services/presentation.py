"""
幻灯片服务模块
包含幻灯片相关的业务逻辑
"""

from typing import List, Optional
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.presentation import Presentation, Slide
from app.schemas.presentation import (
    PresentationCreate, 
    PresentationUpdate, 
    SlideCreate, 
    SlideUpdate
)


class PresentationService:
    """幻灯片演示文稿服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, presentation_id: UUID) -> Optional[Presentation]:
        """根据ID获取演示文稿"""
        return self.db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
    
    def get_user_presentations(
        self, 
        user_id: UUID, 
        skip: int = 0, 
        limit: int = 10,
        search: Optional[str] = None
    ) -> tuple[List[Presentation], int]:
        """获取用户的演示文稿列表"""
        query = self.db.query(Presentation).filter(Presentation.owner_id == user_id)
        
        # 搜索过滤
        if search:
            query = query.filter(
                Presentation.title.contains(search) |
                Presentation.description.contains(search)
            )
        
        # 获取总数
        total = query.count()
        
        # 分页查询
        presentations = query.order_by(
            Presentation.updated_at.desc()
        ).offset(skip).limit(limit).all()
        
        return presentations, total
    
    def create(
        self, 
        presentation_create: PresentationCreate, 
        user_id: UUID
    ) -> Presentation:
        """创建新的演示文稿"""
        db_presentation = Presentation(
            title=presentation_create.title,
            description=presentation_create.description,
            theme_settings=presentation_create.theme_settings,
            is_public=presentation_create.is_public,
            owner_id=user_id
        )
        
        self.db.add(db_presentation)
        self.db.commit()
        self.db.refresh(db_presentation)
        
        return db_presentation
    
    def update(
        self, 
        presentation_id: UUID, 
        presentation_update: PresentationUpdate,
        user_id: UUID
    ) -> Optional[Presentation]:
        """更新演示文稿"""
        presentation = self.db.query(Presentation).filter(
            Presentation.id == presentation_id,
            Presentation.owner_id == user_id
        ).first()
        
        if not presentation:
            return None
        
        # 更新字段
        if presentation_update.title is not None:
            presentation.title = presentation_update.title
        if presentation_update.description is not None:
            presentation.description = presentation_update.description
        if presentation_update.theme_settings is not None:
            presentation.theme_settings = presentation_update.theme_settings
        if presentation_update.is_public is not None:
            presentation.is_public = presentation_update.is_public
        
        self.db.commit()
        self.db.refresh(presentation)
        
        return presentation
    
    def delete(self, presentation_id: UUID, user_id: UUID) -> bool:
        """删除演示文稿"""
        presentation = self.db.query(Presentation).filter(
            Presentation.id == presentation_id,
            Presentation.owner_id == user_id
        ).first()
        
        if not presentation:
            return False
        
        self.db.delete(presentation)
        self.db.commit()
        
        return True
    
    def get_slides(self, presentation_id: UUID) -> List[Slide]:
        """获取演示文稿的所有幻灯片"""
        return self.db.query(Slide).filter(
            Slide.presentation_id == presentation_id
        ).order_by(Slide.slide_index).all()


class SlideService:
    """幻灯片页面服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, slide_id: UUID) -> Optional[Slide]:
        """根据ID获取幻灯片"""
        return self.db.query(Slide).filter(Slide.id == slide_id).first()
    
    def create(
        self, 
        slide_create: SlideCreate, 
        presentation_id: UUID
    ) -> Slide:
        """创建新的幻灯片"""
        db_slide = Slide(
            slide_index=slide_create.slide_index,
            layout_type=slide_create.layout_type,
            content=slide_create.content,
            styles=slide_create.styles,
            presentation_id=presentation_id
        )
        
        self.db.add(db_slide)
        self.db.commit()
        self.db.refresh(db_slide)
        
        return db_slide
    
    def update(
        self, 
        slide_id: UUID, 
        slide_update: SlideUpdate
    ) -> Optional[Slide]:
        """更新幻灯片"""
        slide = self.get_by_id(slide_id)
        if not slide:
            return None
        
        # 更新字段
        if slide_update.slide_index is not None:
            slide.slide_index = slide_update.slide_index
        if slide_update.layout_type is not None:
            slide.layout_type = slide_update.layout_type
        if slide_update.content is not None:
            slide.content = slide_update.content
        if slide_update.styles is not None:
            slide.styles = slide_update.styles
        
        self.db.commit()
        self.db.refresh(slide)
        
        return slide
    
    def delete(self, slide_id: UUID) -> bool:
        """删除幻灯片"""
        slide = self.get_by_id(slide_id)
        if not slide:
            return False
        
        self.db.delete(slide)
        self.db.commit()
        
        return True 