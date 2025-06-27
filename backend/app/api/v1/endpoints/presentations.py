"""
演示文稿管理API接口 - 基础CRUD操作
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
    PaginationInfo,
    SlideCreate,
    SlideUpdate,
    SlideResponse,
    SlideBatchUpdate,
)
from app.services.presentation import PresentationService

router = APIRouter()
logger = get_logger(__name__)


@router.get("", response_model=PresentationListResponse)
async def get_presentations(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量"),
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
            "limit": limit,
            "search": search
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_list"
    )
    
    presentations, total = await presentation_service.get_user_presentations(
        user_id=current_user.id,
        page=page,
        size=limit,
        search=search
    )
    
    # 在API层进行ORM到Pydantic的转换
    presentation_responses = []
    for p in presentations:
        # 获取幻灯片数量
        slides = await presentation_service.get_slides(str(p.id))
        slide_count = len(slides)
        
        presentation_responses.append(PresentationResponse(
            id=str(p.id),
            title=p.title,
            description=p.description or "",
            theme_id=p.theme_id,
            user_id=str(p.user_id),
            slide_count=slide_count,
            is_public=p.is_public,
            created_at=p.created_at,
            updated_at=p.updated_at
        ))
    
    # 构建分页信息
    total_pages = (total + limit - 1) // limit
    pagination = PaginationInfo(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )
    
    logger.user_action(
        action="查看幻灯片列表",
        user_id=str(current_user.id),
        details={
            "total_count": total,
            "page": page,
            "limit": limit,
            "search": search
        },
        request_id=getattr(request.state, "request_id", None)
    )
    
    return PresentationListResponse(
        data=presentation_responses,
        pagination=pagination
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
    
    logger.user_action(
        action="查看幻灯片详情",
        user_id=str(current_user.id),
        details={
            "presentation_id": presentation_id,
            "title": presentation.title,
            "slides_count": len(slides)
        },
        request_id=getattr(request.state, "request_id", None)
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
            slide_count=0,  # 新创建的演示文稿默认没有幻灯片
            is_public=presentation.is_public,
            created_at=presentation.created_at,
            updated_at=presentation.updated_at
        )
        
        logger.user_action(
            action="创建幻灯片",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "title": presentation.title,
                "theme_id": presentation.theme_id
            },
            request_id=getattr(req.state, "request_id", None)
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
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.put("/{presentation_id}", response_model=PresentationDetailResponse)
async def update_presentation(
    req: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: PresentationCreate = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationDetailResponse:
    """更新演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="更新幻灯片请求",
        extra_data={
            "presentation_id": presentation_id,
            "title": request.title,
            "description": request.description,
            "theme_id": request.theme_id
        },
        user_id=str(current_user.id),
        request_id=getattr(req.state, "request_id", None),
        operation="presentation_update_attempt"
    )
    
    try:
        # 更新演示文稿
        updated_presentation = await presentation_service.update_presentation(
            presentation_id=presentation_id,
            user_id=current_user.id,
            title=request.title,
            description=request.description,
            theme_id=request.theme_id
        )
        
        if not updated_presentation:
            logger.warning(
                message="演示文稿不存在或无权访问",
                extra_data={"presentation_id": presentation_id},
                user_id=str(current_user.id),
                request_id=getattr(req.state, "request_id", None),
                operation="presentation_update_not_found"
            )
            raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
        
        # 获取更新后的幻灯片
        slides = await presentation_service.get_slides(presentation_id)
        
        # 构建theme_settings
        theme_settings = None
        if updated_presentation.theme_id:
            theme_settings = {
                "name": updated_presentation.theme_id,
                "colors": {
                    "primary": "#4339e6",
                    "secondary": "#f5f7fb"
                }
            }
        
        # 构建响应数据
        presentation_detail = PresentationDetailInfo(
            id=str(updated_presentation.id),
            title=updated_presentation.title,
            description=updated_presentation.description or "",
            theme_settings=theme_settings,
            created_at=updated_presentation.created_at,
            updated_at=updated_presentation.updated_at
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
        
        logger.user_action(
            action="更新幻灯片",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "title": updated_presentation.title,
                "theme_id": updated_presentation.theme_id
            },
            request_id=getattr(req.state, "request_id", None)
        )
        
        logger.info(
            message="幻灯片更新成功",
            extra_data={
                "presentation_id": presentation_id,
                "title": updated_presentation.title
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_update_success"
        )
        
        return PresentationDetailResponse(
            presentation=presentation_detail,
            slides=slide_details
        )
        
    except ValueError as e:
        logger.warning(
            message="更新幻灯片失败",
            extra_data={
                "presentation_id": presentation_id,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_update_failed"
        )
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.delete("/{presentation_id}", status_code=204)
async def delete_presentation(
    req: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="删除幻灯片请求",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(req.state, "request_id", None),
        operation="presentation_delete_attempt"
    )
    
    # 删除演示文稿
    deleted = await presentation_service.delete_presentation(
        presentation_id=presentation_id,
        user_id=current_user.id
    )
    
    if not deleted:
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_delete_not_found"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    logger.user_action(
        action="删除幻灯片",
        user_id=str(current_user.id),
        details={"presentation_id": presentation_id},
        request_id=getattr(req.state, "request_id", None)
    )
    
    logger.info(
        message="幻灯片删除成功",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(req.state, "request_id", None),
        operation="presentation_delete_success"
    )


# =============================================================================
# 幻灯片编辑相关接口
# =============================================================================

@router.post("/{presentation_id}/slides", response_model=SlideResponse, status_code=201)
async def create_slide(
    request: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    slide_data: SlideCreate = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SlideResponse:
    """在指定演示文稿中创建新的幻灯片"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="创建新幻灯片",
        extra_data={
            "presentation_id": presentation_id,
            "slide_index": slide_data.slide_index,
            "layout_type": slide_data.layout_type
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slide_create"
    )
    
    # 验证演示文稿是否存在且用户有权限
    presentation = await presentation_service.get_presentation(
        presentation_id=presentation_id,
        user_id=current_user.id
    )
    
    if not presentation:
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slide_create_no_permission"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    # 创建幻灯片
    slide = await presentation_service.create_slide(
        presentation_id=presentation_id,
        slide_index=slide_data.slide_index,
        layout_type=slide_data.layout_type,
        content=slide_data.content,
        styles=slide_data.styles
    )
    
    logger.user_action(
        action="创建幻灯片",
        user_id=str(current_user.id),
        details={
            "presentation_id": presentation_id,
            "slide_id": str(slide.id),
            "slide_index": slide.slide_index,
            "layout_type": slide.layout_type
        },
        request_id=getattr(request.state, "request_id", None)
    )
    
    return SlideResponse(
        id=str(slide.id),
        slide_index=slide.slide_index,
        layout_type=slide.layout_type,
        content=slide.content,
        styles=slide.styles,
        presentation_id=str(slide.presentation_id),
        created_at=slide.created_at,
        updated_at=slide.updated_at
    )


@router.put("/slides/{slide_id}", response_model=SlideResponse)
async def update_slide(
    request: Request,
    slide_id: str = Path(..., description="幻灯片ID"),
    slide_data: SlideUpdate = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SlideResponse:
    """更新指定幻灯片的内容"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="更新幻灯片",
        extra_data={
            "slide_id": slide_id,
            "has_content": slide_data.content is not None,
            "has_styles": slide_data.styles is not None
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slide_update"
    )
    
    # 获取幻灯片及验证权限
    slide = await presentation_service.get_slide_with_permission(
        slide_id=slide_id,
        user_id=current_user.id
    )
    
    if not slide:
        logger.warning(
            message="幻灯片不存在或无权访问",
            extra_data={"slide_id": slide_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slide_update_no_permission"
        )
        raise HTTPException(status_code=404, detail="幻灯片不存在或无权访问")
    
    # 更新幻灯片
    updated_slide = await presentation_service.update_slide(
        slide_id=slide_id,
        content=slide_data.content,
        styles=slide_data.styles,
        layout_type=slide_data.layout_type
    )
    
    logger.user_action(
        action="更新幻灯片",
        user_id=str(current_user.id),
        details={
            "slide_id": slide_id,
            "presentation_id": str(slide.presentation_id),
            "changes": {
                "content_updated": slide_data.content is not None,
                "styles_updated": slide_data.styles is not None,
                "layout_updated": slide_data.layout_type is not None
            }
        },
        request_id=getattr(request.state, "request_id", None)
    )
    
    return SlideResponse(
        id=str(updated_slide.id),
        slide_index=updated_slide.slide_index,
        layout_type=updated_slide.layout_type,
        content=updated_slide.content,
        styles=updated_slide.styles,
        presentation_id=str(updated_slide.presentation_id),
        created_at=updated_slide.created_at,
        updated_at=updated_slide.updated_at
    )


@router.delete("/slides/{slide_id}", status_code=204)
async def delete_slide(
    request: Request,
    slide_id: str = Path(..., description="幻灯片ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除指定的幻灯片"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="删除幻灯片",
        extra_data={"slide_id": slide_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slide_delete"
    )
    
    # 获取幻灯片及验证权限
    slide = await presentation_service.get_slide_with_permission(
        slide_id=slide_id,
        user_id=current_user.id
    )
    
    if not slide:
        logger.warning(
            message="幻灯片不存在或无权访问",
            extra_data={"slide_id": slide_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slide_delete_no_permission"
        )
        raise HTTPException(status_code=404, detail="幻灯片不存在或无权访问")
    
    # 删除幻灯片
    await presentation_service.delete_slide(slide_id=slide_id)
    
    logger.user_action(
        action="删除幻灯片",
        user_id=str(current_user.id),
        details={
            "slide_id": slide_id,
            "presentation_id": str(slide.presentation_id),
            "slide_index": slide.slide_index
        },
        request_id=getattr(request.state, "request_id", None)
    )


@router.put("/{presentation_id}/slides/batch", response_model=List[SlideResponse])
async def update_slides_batch(
    request: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    batch_data: SlideBatchUpdate = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> List[SlideResponse]:
    """批量更新幻灯片（主要用于重新排序）"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="批量更新幻灯片",
        extra_data={
            "presentation_id": presentation_id,
            "slides_count": len(batch_data.slides)
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slides_batch_update"
    )
    
    # 验证演示文稿是否存在且用户有权限
    presentation = await presentation_service.get_presentation(
        presentation_id=presentation_id,
        user_id=current_user.id
    )
    
    if not presentation:
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slides_batch_update_no_permission"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    # 批量更新幻灯片
    updated_slides = await presentation_service.update_slides_batch(
        presentation_id=presentation_id,
        slides_data=batch_data.slides
    )
    
    logger.user_action(
        action="批量更新幻灯片",
        user_id=str(current_user.id),
        details={
            "presentation_id": presentation_id,
            "updated_slides_count": len(updated_slides),
            "slide_ids": [str(slide.id) for slide in updated_slides]
        },
        request_id=getattr(request.state, "request_id", None)
    )
    
    return [
        SlideResponse(
            id=str(slide.id),
            slide_index=slide.slide_index,
            layout_type=slide.layout_type,
            content=slide.content,
            styles=slide.styles,
            presentation_id=str(slide.presentation_id),
            created_at=slide.created_at,
            updated_at=slide.updated_at
        )
        for slide in updated_slides
    ]


@router.get("/slides/{slide_id}", response_model=SlideResponse)
async def get_slide(
    request: Request,
    slide_id: str = Path(..., description="幻灯片ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SlideResponse:
    """获取单个幻灯片的详细信息"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取幻灯片详情",
        extra_data={"slide_id": slide_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slide_get"
    )
    
    # 获取幻灯片及验证权限
    slide = await presentation_service.get_slide_with_permission(
        slide_id=slide_id,
        user_id=current_user.id
    )
    
    if not slide:
        logger.warning(
            message="幻灯片不存在或无权访问",
            extra_data={"slide_id": slide_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slide_get_no_permission"
        )
        raise HTTPException(status_code=404, detail="幻灯片不存在或无权访问")
    
    logger.user_action(
        action="查看幻灯片详情",
        user_id=str(current_user.id),
        details={
            "slide_id": slide_id,
            "presentation_id": str(slide.presentation_id),
            "slide_index": slide.slide_index
        },
        request_id=getattr(request.state, "request_id", None)
    )
    
    return SlideResponse(
        id=str(slide.id),
        slide_index=slide.slide_index,
        layout_type=slide.layout_type,
        content=slide.content,
        styles=slide.styles,
        presentation_id=str(slide.presentation_id),
        created_at=slide.created_at,
        updated_at=slide.updated_at
    )



 