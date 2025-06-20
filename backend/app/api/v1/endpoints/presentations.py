"""
幻灯片管理API接口
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import (
    PresentationCreate,
    PresentationListResponse,
    PresentationResponse,
    PresentationDetailResponse,
    PresentationDetailInfo,
    SlideDetailInfo,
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


@router.get("/{presentation_id}", response_model=PresentationDetailResponse)
async def get_presentation(
    request: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationDetailResponse:
    """获取演示文稿详情"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取幻灯片详情",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_detail"
    )
    
    # 获取演示文稿和幻灯片
    result = await presentation_service.get_presentation_with_slides(
        presentation_id=presentation_id,
        user_id=current_user.id
    )
    
    if not result:
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="presentation_detail_not_found"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    presentation, slides = result
    
    # 构建theme_settings（如果有theme_id的话，目前先返回简单的结构）
    theme_settings = None
    if presentation.theme_id:
        theme_settings = {
            "name": presentation.theme_id,
            "colors": {
                "primary": "#4339e6",
                "secondary": "#f5f7fb"
            }
        }
    
    # 构建响应数据
    presentation_detail = PresentationDetailInfo(
        id=str(presentation.id),
        title=presentation.title,
        description=presentation.description or "",
        theme_settings=theme_settings,
        created_at=presentation.created_at,
        updated_at=presentation.updated_at
    )
    
    slide_details = [
        SlideDetailInfo(
            id=str(slide.id),
            slide_index=slide.slide_index,
            layout_type=slide.layout_type,
            content=slide.content or {},
            styles=slide.styles or {}
        )
        for slide in slides
    ]
    
    log_user_action(
        action="查看幻灯片详情",
        user_id=str(current_user.id),
        details={
            "presentation_id": presentation_id,
            "title": presentation.title,
            "slides_count": len(slides)
        },
        request=request
    )
    
    logger.info(
        message="幻灯片详情获取成功",
        extra_data={
            "presentation_id": presentation_id,
            "slides_count": len(slides)
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_detail_success"
    )
    
    return PresentationDetailResponse(
        presentation=presentation_detail,
        slides=slide_details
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
 