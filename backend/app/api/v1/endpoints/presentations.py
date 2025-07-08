"""
演示文稿API接口 - 基于新架构重构
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query, Path, Request, status, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
import os
from datetime import datetime

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.core.config import settings
from app.models.user import User
from app.schemas.presentation import (
    PresentationCreate,
    PresentationUpdate,
    PresentationListResponse,
    PresentationResponse,
    PaginationInfo,
)
from app.schemas.export import (
    ExportRequest,
    ExportTaskResponse,
    ExportStatusResponse,
    ExportDownloadResponse,
)
from app.services.presentation import PresentationService
from app.tasks.export_tasks import export_presentation_to_pptx, cleanup_export_files
from app.core.celery_app import celery_app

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
    """获取用户的演示文稿列表"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取演示文稿列表",
        extra_data={
            "page": page,
            "limit": limit,
            "search": search
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_list"
    )
    
    # 计算skip值
    skip = (page - 1) * limit
    
    try:
        result = await presentation_service.get_user_presentations(
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            search=search
        )
        
        logger.user_action(
            action="查看演示文稿列表",
            user_id=str(current_user.id),
            details={
                "total_count": result.pagination.total,
                "page": page,
                "limit": limit,
                "search": search
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return result
        
    except Exception as e:
        logger.error(
            message="获取演示文稿列表失败",
            operation="presentation_list_failed",
            exception=e,
            extra_data={
                "user_id": str(current_user.id),
                "page": page,
                "limit": limit
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取演示文稿列表失败"
        )


@router.get("/public", response_model=PresentationListResponse)
async def get_public_presentations(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db),
) -> PresentationListResponse:
    """获取公开的演示文稿列表"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取公开演示文稿列表",
        extra_data={
            "page": page,
            "limit": limit,
            "search": search
        },
        request_id=getattr(request.state, "request_id", None),
        operation="public_presentation_list"
    )
    
    # 计算skip值
    skip = (page - 1) * limit
    
    try:
        result = await presentation_service.get_public_presentations(
            skip=skip,
            limit=limit,
            search=search
        )
        
        return result
        
    except Exception as e:
        logger.error(
            message="获取公开演示文稿列表失败",
            operation="public_presentation_list_failed",
            exception=e,
            extra_data={
                "page": page,
                "limit": limit
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取公开演示文稿列表失败"
        )


@router.get("/{presentation_id}", response_model=PresentationResponse)
async def get_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """获取演示文稿详情"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取演示文稿详情",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_detail"
    )
    
    try:
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="查看演示文稿详情",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "title": presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return presentation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="获取演示文稿详情失败",
            operation="presentation_detail_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取演示文稿详情失败"
        )


@router.post("", response_model=PresentationResponse, status_code=status.HTTP_201_CREATED)
async def create_presentation(
    request: Request,
    create_data: PresentationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """创建演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="创建演示文稿",
        extra_data={
            "title": create_data.title,
            "theme": create_data.theme,
            "language": create_data.language
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_create"
    )
    
    try:
        presentation = await presentation_service.create_presentation(
            create_data=create_data,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="创建演示文稿",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation.id,
                "title": presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return presentation
        
    except Exception as e:
        logger.error(
            message="创建演示文稿失败",
            operation="presentation_create_failed",
            exception=e,
            extra_data={
                "user_id": str(current_user.id),
                "title": create_data.title
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建演示文稿失败"
        )


@router.put("/{presentation_id}", response_model=PresentationResponse)
async def update_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    update_data: PresentationUpdate = ...,
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """更新演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="更新演示文稿",
        extra_data={
            "presentation_id": presentation_id,
            "title": update_data.title
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_update"
    )
    
    try:
        presentation = await presentation_service.update_presentation(
            presentation_id=presentation_id,
            update_data=update_data,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="更新演示文稿",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "title": presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return presentation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="更新演示文稿失败",
            operation="presentation_update_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新演示文稿失败"
        )


@router.delete("/batch", status_code=status.HTTP_200_OK)
async def delete_presentations_batch(
    request: Request,
    presentation_ids: List[str],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """批量删除演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="批量删除演示文稿",
        extra_data={
            "presentation_ids": presentation_ids,
            "count": len(presentation_ids)
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_batch_delete"
    )
    
    try:
        deleted_count = 0
        failed_count = 0
        
        for presentation_id in presentation_ids:
            try:
                await presentation_service.delete_presentation(
                    presentation_id=presentation_id,
                    user_id=current_user.id
                )
                deleted_count += 1
            except HTTPException as e:
                # 记录单个删除失败，但继续处理其他演示文稿
                logger.warning(
                    message=f"删除演示文稿失败: {presentation_id}",
                    extra_data={
                        "presentation_id": presentation_id,
                        "error": str(e)
                    },
                    user_id=str(current_user.id),
                    operation="presentation_single_delete_failed"
                )
                failed_count += 1
        
        logger.user_action(
            action="批量删除演示文稿",
            user_id=str(current_user.id),
            details={
                "total_count": len(presentation_ids),
                "deleted_count": deleted_count,
                "failed_count": failed_count
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        if failed_count > 0:
            return {
                "success": deleted_count > 0,
                "message": f"删除了 {deleted_count} 个演示文稿，{failed_count} 个删除失败",
                "deleted_count": deleted_count,
                "failed_count": failed_count,
                "partial_success": deleted_count > 0
            }
        
        return {
            "success": True,
            "message": f"成功删除 {deleted_count} 个演示文稿",
            "deleted_count": deleted_count,
            "failed_count": 0
        }
        
    except Exception as e:
        logger.error(
            message="批量删除演示文稿失败",
            operation="presentation_batch_delete_failed",
            exception=e,
            extra_data={
                "presentation_ids": presentation_ids,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="批量删除演示文稿失败"
        )


@router.delete("/{presentation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="删除演示文稿",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_delete"
    )
    
    try:
        await presentation_service.delete_presentation(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="删除演示文稿",
            user_id=str(current_user.id),
            details={"presentation_id": presentation_id},
            request_id=getattr(request.state, "request_id", None)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="删除演示文稿失败",
            operation="presentation_delete_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除演示文稿失败"
        )


@router.post("/{presentation_id}/duplicate", response_model=PresentationResponse, status_code=status.HTTP_201_CREATED)
async def duplicate_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    new_title: Optional[str] = Query(None, description="新标题"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """复制演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="复制演示文稿",
        extra_data={
            "presentation_id": presentation_id,
            "new_title": new_title
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_duplicate"
    )
    
    try:
        # 获取原演示文稿
        original = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 构建复制的数据
        create_data = PresentationCreate(
            title=new_title or f"{original.title} (Copy)",
            content=original.content,
            theme=original.theme,
            image_model=original.image_model,
            presentation_style=original.presentation_style,
            language=original.language,
            outline=original.outline,
            is_public=False  # 复制的演示文稿默认为私有
        )
        
        # 创建新的演示文稿
        duplicated = await presentation_service.create_presentation(
            create_data=create_data,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="复制演示文稿",
            user_id=str(current_user.id),
            details={
                "original_id": presentation_id,
                "duplicated_id": duplicated.id,
                "title": duplicated.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return duplicated
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="复制演示文稿失败",
            operation="presentation_duplicate_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="复制演示文稿失败"
        )


@router.post("/{presentation_id}/share", response_model=PresentationResponse)
async def share_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """分享演示文稿（设置为公开）"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="分享演示文稿",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="share_presentation"
    )
    
    try:
        # 验证演示文稿所有权
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 设置为公开
        update_data = PresentationUpdate(is_public=True)
        updated_presentation = await presentation_service.update_presentation(
            presentation_id=presentation_id,
            update_data=update_data,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="分享演示文稿",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "title": updated_presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return updated_presentation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="分享演示文稿失败",
            operation="share_presentation_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="分享演示文稿失败"
        )


@router.post("/{presentation_id}/unshare", response_model=PresentationResponse)
async def unshare_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """取消分享演示文稿（设置为私有）"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="取消分享演示文稿",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="unshare_presentation"
    )
    
    try:
        # 验证演示文稿所有权
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 设置为私有
        update_data = PresentationUpdate(is_public=False)
        updated_presentation = await presentation_service.update_presentation(
            presentation_id=presentation_id,
            update_data=update_data,
            user_id=current_user.id
        )
        
        logger.user_action(
            action="取消分享演示文稿",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "title": updated_presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return updated_presentation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="取消分享演示文稿失败",
            operation="unshare_presentation_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="取消分享演示文稿失败"
        )


@router.get("/shared/{presentation_id}", response_model=PresentationResponse)
async def get_shared_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    request: Request = ...,
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """获取公开分享的演示文稿（无需登录）"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取公开分享的演示文稿",
        extra_data={"presentation_id": presentation_id},
        request_id=getattr(request.state, "request_id", None),
        operation="get_shared_presentation"
    )
    
    try:
        # 只获取公开的演示文稿，不检查用户权限
        presentation = await presentation_service.get_public_presentation_by_id(
            presentation_id=presentation_id
        )
        
        return presentation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="获取公开分享的演示文稿失败",
            operation="get_shared_presentation_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取公开分享的演示文稿失败"
        )


# ===== 导出相关接口 =====

@router.post("/{presentation_id}/export", response_model=ExportTaskResponse)
async def export_presentation(
    presentation_id: str = Path(..., description="演示文稿ID"),
    export_data: ExportRequest = ...,
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ExportTaskResponse:
    """导出演示文稿"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="开始导出演示文稿",
        extra_data={
            "presentation_id": presentation_id,
            "format": export_data.format
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="export_presentation"
    )
    
    try:
        # 验证演示文稿所有权
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 目前只支持PPTX格式
        if export_data.format.lower() != "pptx":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="目前只支持PPTX格式导出"
            )
        
        # 创建导出任务
        task = export_presentation_to_pptx.delay(
            presentation_id=presentation_id,
            user_id=str(current_user.id),
            export_options=export_data.options or {}
        )
        
        logger.user_action(
            action="创建导出任务",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "task_id": task.id,
                "format": export_data.format,
                "title": presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return ExportTaskResponse(
            task_id=task.id,
            status="PENDING",
            presentation_id=presentation_id,
            format=export_data.format,
            created_at=datetime.utcnow()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="创建导出任务失败",
            operation="export_presentation_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "user_id": str(current_user.id),
                "format": export_data.format
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建导出任务失败"
        )


@router.get("/{presentation_id}/export/{task_id}/status", response_model=ExportStatusResponse)
async def get_export_status(
    presentation_id: str = Path(..., description="演示文稿ID"),
    task_id: str = Path(..., description="任务ID"),
    request: Request = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ExportStatusResponse:
    """获取导出任务状态"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="查询导出任务状态",
        extra_data={
            "presentation_id": presentation_id,
            "task_id": task_id
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="get_export_status"
    )
    
    try:
        # 验证演示文稿所有权
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 获取任务状态
        task_result = celery_app.AsyncResult(task_id)
        
        # 构建响应
        response = ExportStatusResponse(
            task_id=task_id,
            status=task_result.status
        )
        
        # 处理不同的任务状态
        try:
            if task_result.status == "PENDING":
                # 任务等待中
                response.progress = 0
                response.step = "任务队列中"
            elif task_result.status == "PROGRESS":
                # 任务进行中
                if hasattr(task_result, 'info') and task_result.info and isinstance(task_result.info, dict):
                    response.progress = task_result.info.get("progress", 0)
                    response.step = task_result.info.get("step", "处理中")
                else:
                    response.progress = 50
                    response.step = "处理中"
            elif task_result.status == "SUCCESS":
                # 任务成功
                if hasattr(task_result, 'result') and task_result.result:
                    response.result = task_result.result
                response.progress = 100
                response.step = "完成"
            elif task_result.status == "FAILURE":
                # 任务失败
                response.progress = 0
                response.step = "失败"
                
                # 尝试获取错误信息
                try:
                    if hasattr(task_result, 'info') and task_result.info:
                        if isinstance(task_result.info, dict):
                            response.error = task_result.info.get("error", "导出失败")
                        else:
                            response.error = str(task_result.info)
                    else:
                        response.error = "导出任务失败"
                except Exception:
                    response.error = "导出任务失败"
            elif task_result.status == "REVOKED":
                # 任务被撤销
                response.progress = 0
                response.step = "任务已取消"
                response.error = "任务被撤销"
            else:
                # 其他状态（如RETRY等）
                response.progress = 0
                response.step = f"任务状态: {task_result.status}"
                
        except Exception as status_error:
            # 处理状态查询中的异常
            logger.warning(
                message="获取任务详细状态时出错",
                extra_data={
                    "task_id": task_id,
                    "task_status": task_result.status,
                    "error": str(status_error)
                }
            )
            # 设置默认状态
            if task_result.status == "FAILURE":
                response.error = "导出任务失败"
                response.step = "失败"
            else:
                response.step = f"状态: {task_result.status}"
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="获取导出任务状态失败",
            operation="get_export_status_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "task_id": task_id,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取导出任务状态失败"
        )


@router.get("/{presentation_id}/export/download/{file_name}")
async def download_exported_file(
    presentation_id: str = Path(..., description="演示文稿ID"),
    file_name: str = Path(..., description="文件名"),
    request: Request = ...,
    background_tasks: BackgroundTasks = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """下载导出的文件"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="下载导出文件",
        extra_data={
            "presentation_id": presentation_id,
            "file_name": file_name
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="download_exported_file"
    )
    
    try:
        # 验证演示文稿所有权
        presentation = await presentation_service.get_presentation_by_id(
            presentation_id=presentation_id,
            user_id=current_user.id
        )
        
        # 构建文件路径
        from pathlib import Path
        export_dir = Path(settings.export_dir)
        file_path = export_dir / file_name
        
        # 检查文件是否存在
        if not file_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文件不存在"
            )
        
        # 安全检查：确保文件名包含演示文稿ID（防止访问其他文件）
        if presentation_id[:8] not in file_name:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权限访问此文件"
            )
        
        logger.user_action(
            action="下载导出文件",
            user_id=str(current_user.id),
            details={
                "presentation_id": presentation_id,
                "file_name": file_name,
                "file_size": file_path.stat().st_size,
                "title": presentation.title
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        # 添加后台任务：24小时后清理文件
        background_tasks.add_task(
            cleanup_export_files.apply_async,
            args=[str(file_path)],
            countdown=24 * 3600  # 24小时后执行
        )
        
        # 返回文件
        return FileResponse(
            path=str(file_path),
            filename=file_name,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="下载导出文件失败",
            operation="download_exported_file_failed",
            exception=e,
            extra_data={
                "presentation_id": presentation_id,
                "file_name": file_name,
                "user_id": str(current_user.id)
            }
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="下载导出文件失败"
        )