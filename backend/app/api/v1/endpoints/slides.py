"""
幻灯片API接口 - 独立的幻灯片CRUD操作
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Path
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import (
    SlideUpdate,
    SlideResponse,
)
from app.services.presentation import PresentationService

router = APIRouter()
logger = get_logger(__name__)


@router.get("/{slide_id}", response_model=SlideResponse)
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


@router.put("/{slide_id}", response_model=SlideResponse)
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


@router.delete("/{slide_id}", status_code=204)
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