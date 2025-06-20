"""
幻灯片管理API接口
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import (
    PresentationCreate,
    PresentationListResponse,
    PresentationResponse,
)
from app.services.presentation import PresentationService
from app.utils.logging_utils import log_user_action

router = APIRouter()
logger = get_logger(__name__)


@router.get("", response_model=PresentationListResponse)
async def get_presentations(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationListResponse:
    """获取用户的幻灯片列表"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取幻灯片列表",
        extra_data={
            "page": page,
            "size": size,
            "search": search
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_list"
    )
    
    presentations, total = await presentation_service.get_user_presentations(
        user_id=current_user.id,
        page=page,
        size=size,
        search=search
    )
    
    # 在API层进行ORM到Pydantic的转换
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
    
    log_user_action(
        action="查看幻灯片列表",
        user_id=str(current_user.id),
        details={
            "total_count": total,
            "page": page,
            "size": size,
            "search": search
        },
        request=request
    )
    
    return PresentationListResponse(
        presentations=presentation_responses,
        total=total,
        page=page,
        size=size
    )


@router.post("", response_model=PresentationResponse, status_code=201)
async def create_presentation(
    req: Request,
    request: PresentationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """创建新的幻灯片"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="创建幻灯片请求",
        extra_data={
            "title": request.title,
            "description": request.description,
            "theme_id": request.theme_id
        },
        user_id=str(current_user.id),
        request_id=getattr(req.state, "request_id", None),
        operation="presentation_create_attempt"
    )
    
    try:
        # 服务层现在返回ORM模型
        presentation = await presentation_service.create_presentation(
            user_id=current_user.id,
            title=request.title,
            description=request.description,
            theme_id=request.theme_id
        )
        
        # 在API层进行ORM到Pydantic的转换
        presentation_response = PresentationResponse(
            id=str(presentation.id),
            title=presentation.title,
            description=presentation.description or "",
            theme_id=presentation.theme_id,
            user_id=str(presentation.user_id),
            created_at=presentation.created_at,
            updated_at=presentation.updated_at
        )
        
        log_user_action(
            action="创建幻灯片",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "title": presentation.title,
                "theme_id": presentation.theme_id
            },
            request=req
        )
        
        logger.info(
            message="幻灯片创建成功",
            extra_data={
                "presentation_id": str(presentation.id),
                "title": presentation.title
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_create_success"
        )
        
        return presentation_response
    except ValueError as e:
        logger.warning(
            message="创建幻灯片失败",
            extra_data={
                "title": request.title,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_create_failed"
        )
        raise HTTPException(status_code=400, detail=str(e))
 