"""
幻灯片演示文稿相关的API路由
"""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.presentation import (
    Presentation,
    PresentationCreate,
    PresentationList,
    PresentationUpdate,
    PresentationWithSlides
)
from app.services.presentation import PresentationService

router = APIRouter()


@router.get("", response_model=PresentationList)
def get_presentations(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> PresentationList:
    """获取用户的演示文稿列表"""
    presentation_service = PresentationService(db)
    
    skip = (page - 1) * limit
    presentations, total = presentation_service.get_user_presentations(
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        search=search
    )
    
    return PresentationList(
        data=presentations,
        pagination={
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": (total + limit - 1) // limit
        }
    )


@router.post("", response_model=Presentation, status_code=status.HTTP_201_CREATED)
def create_presentation(
    presentation_create: PresentationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> Presentation:
    """创建新的演示文稿"""
    presentation_service = PresentationService(db)
    presentation = presentation_service.create(
        presentation_create=presentation_create,
        user_id=current_user.id
    )
 