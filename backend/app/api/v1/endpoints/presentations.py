"""
幻灯片管理API接口
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.presentation import (
    CreatePresentationRequest,
    PresentationListResponse,
    PresentationResponse,
)
from app.services.presentation import PresentationService

router = APIRouter()


@router.get("", response_model=PresentationListResponse)
async def get_presentations(
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PresentationListResponse:
    """获取用户的幻灯片列表"""
    presentation_service = PresentationService(db)
    
    presentations, total = presentation_service.get_user_presentations(
        user_id=current_user.id,
        page=page,
        size=size,
        search=search
    )
    
    return PresentationListResponse(
        presentations=presentations,
        total=total,
        page=page,
        size=size
    )


@router.post("", response_model=PresentationResponse, status_code=201)
async def create_presentation(
    request: CreatePresentationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PresentationResponse:
    """创建新的幻灯片"""
    presentation_service = PresentationService(db)
    
    try:
        presentation = presentation_service.create_presentation(
            user_id=current_user.id,
            title=request.title,
            description=request.description,
            theme_id=request.theme_id
        )
        return presentation
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
 