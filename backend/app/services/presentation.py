"""
幻灯片服务模块
包含幻灯片相关的业务逻辑
"""

from typing import List, Optional, Tuple, Union
from uuid import UUID, uuid4

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.models.presentation import Presentation, Slide
from app.schemas.presentation import PresentationResponse


class PresentationService:
    """幻灯片演示文稿服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, presentation_id: str) -> Optional[Presentation]:
        """根据ID获取演示文稿"""
        return self.db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
    
    def get_user_presentations(
        self, 
        user_id: Union[UUID, str], 
        page: int = 1, 
        size: int = 10,
        search: Optional[str] = None
    ) -> Tuple[List[PresentationResponse], int]:
        """获取用户的演示文稿列表"""
        # 确保user_id是字符串格式
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        query = self.db.query(Presentation).filter(Presentation.user_id == user_id_str)
        
        # 搜索过滤
        if search:
            query = query.filter(
                or_(
                    Presentation.title.contains(search),
                    Presentation.description.contains(search)
                )
            )
        
        # 获取总数
        total = query.count()
        
        # 计算偏移量
        offset = (page - 1) * size
        
        # 分页查询
        presentations = query.order_by(
            Presentation.updated_at.desc()
        ).offset(offset).limit(size).all()
        
        # 转换为响应模型
        presentation_responses = [
            PresentationResponse(
                id=str(p.id),
                title=p.title,
                description=p.description or "",
                theme_id=p.theme_id,
                user_id=str(p.user_id),
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in presentations
        ]
        
        return presentation_responses, total
    
    def create_presentation(
        self, 
        user_id: Union[UUID, str],
        title: str,
        description: str = "",
        theme_id: Optional[str] = None
    ) -> PresentationResponse:
        """创建新的演示文稿"""
        # 确保ID都是字符串格式
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        presentation_id = str(uuid4())
        
        db_presentation = Presentation(
            id=presentation_id,
            title=title,
            description=description,
            theme_id=theme_id,
            user_id=user_id_str
        )
        
        self.db.add(db_presentation)
        self.db.commit()
        self.db.refresh(db_presentation)
        
        return PresentationResponse(
            id=str(db_presentation.id),
            title=db_presentation.title,
            description=db_presentation.description or "",
            theme_id=db_presentation.theme_id,
            user_id=str(db_presentation.user_id),
            created_at=db_presentation.created_at,
            updated_at=db_presentation.updated_at
        )
    
    def update_presentation(
        self, 
        presentation_id: str, 
        user_id: Union[UUID, str],
        title: Optional[str] = None,
        description: Optional[str] = None,
        theme_id: Optional[str] = None
    ) -> Optional[PresentationResponse]:
        """更新演示文稿"""
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        
        presentation = self.db.query(Presentation).filter(
            Presentation.id == presentation_id,
            Presentation.user_id == user_id_str
        ).first()
        
        if not presentation:
            return None
        
        # 更新字段
        if title is not None:
            presentation.title = title
        if description is not None:
            presentation.description = description
        if theme_id is not None:
            presentation.theme_id = theme_id
        
        self.db.commit()
        self.db.refresh(presentation)
        
        return PresentationResponse(
            id=str(presentation.id),
            title=presentation.title,
            description=presentation.description or "",
            theme_id=presentation.theme_id,
            user_id=str(presentation.user_id),
            created_at=presentation.created_at,
            updated_at=presentation.updated_at
        )
    
    def delete_presentation(self, presentation_id: str, user_id: Union[UUID, str]) -> bool:
        """删除演示文稿"""
        user_id_str = str(user_id) if isinstance(user_id, UUID) else user_id
        
        presentation = self.db.query(Presentation).filter(
            Presentation.id == presentation_id,
            Presentation.user_id == user_id_str
        ).first()
        
        if not presentation:
            return False
        
        self.db.delete(presentation)
        self.db.commit()
        
        return True
    
    def get_slides(self, presentation_id: str) -> List[Slide]:
        """获取演示文稿的所有幻灯片"""
        return self.db.query(Slide).filter(
            Slide.presentation_id == presentation_id
        ).order_by(Slide.slide_index).all()


 