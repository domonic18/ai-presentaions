"""
图片管理API端点
专门处理图片的基础管理操作（列表、详情、删除、URL获取）
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from datetime import datetime, timedelta

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.base_service import BaseImageService
from app.schemas.image import ImageResponse, ImageListResponse
from app.schemas.common import StandardResponse, ErrorCode, ErrorResponse, PaginationRequest
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter(tags=["Image Management"])


@router.get(
    "/",
    response_model=StandardResponse,
    summary="获取图片列表",
    description="获取当前用户的所有图片列表，支持分页"
)
async def list_images(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回的记录数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    获取用户的图片列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数（1-100）
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 包含图片列表和分页信息的响应
    """
    try:
        logger.info(
            "获取图片列表请求",
            extra_data={
                "skip": skip,
                "limit": limit,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="list_images_request"
        )
        
        # 创建服务实例
        image_service = BaseImageService(db)
        
        # 获取图片列表（使用COS URL）
        result = await image_service.list_images_with_cos_urls(
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        
        logger.info(
            "获取图片列表成功",
            extra_data={
                "total": result.total,
                "returned": len(result.items),
                "skip": skip,
                "limit": limit
            },
            user_id=current_user.id,
            operation="list_images_success"
        )
        
        return StandardResponse(
            status="success",
            message=f"成功获取 {len(result.items)} 张图片",
            data={
                "items": [item.model_dump() for item in result.items],
                "pagination": {
                    "total": result.total,
                    "skip": skip,
                    "limit": limit,
                    "has_next": skip + limit < result.total,
                    "has_prev": skip > 0
                }
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片列表失败",
            extra_data={
                "skip": skip,
                "limit": limit,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取图片列表失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR,
                error_details={
                    "skip": skip,
                    "limit": limit
                }
            ).dict()
        )

@router.get(
    "/list",
    response_model=StandardResponse,
    summary="获取图片列表（兼容接口）",
    description="获取当前用户的所有图片列表，兼容旧版本接口"
)
async def list_images_via_list_endpoint(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回的记录数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    获取用户的图片列表 (兼容旧版本接口)
    
    此端点为了兼容旧版本客户端而保留，建议使用 GET /
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数（1-100）
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 包含图片列表和分页信息的响应
    """
    # 直接调用主要的列表函数
    return await list_images(skip, limit, current_user, db)


@router.get(
    "/{image_id}/url",
    response_model=StandardResponse,
    summary="获取图片访问URL",
    description="获取指定图片的访问URL（COS预签名URL或本地URL）"
)
async def get_image_access_url(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    expires: int = Query(3600, ge=300, le=7200, description="URL有效期（秒）")
) -> StandardResponse:
    """
    获取图片访问URL（COS预签名URL或本地URL）
    
    Args:
        image_id: 图片ID
        current_user: 当前认证用户
        db: 数据库会话
        expires: URL有效期（秒，300-7200）
        
    Returns:
        dict: 包含图片访问URL的响应
    """
    try:
        logger.info(
            "请求图片访问URL",
            extra_data={
                "image_id": image_id,
                "expires": expires,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="get_image_access_url"
        )
        
        # 创建服务实例
        image_service = BaseImageService(db)
        
        # 获取图片信息（使用COS URL）
        image_response = await image_service.get_image_with_cos_url(image_id, current_user.id)
        if not image_response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    message="图片不存在",
                    error_code=ErrorCode.IMAGE_NOT_FOUND,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        # 生成访问URL
        access_url = None
        storage_type = "cos_public"
        expires_at = None
        
        if image_response.image_url and image_response.image_url.strip():
            # 优先使用公开的COS URL（公有读存储桶）
            access_url = image_response.image_url
            storage_type = "cos_public"
        elif image_response.cos_key:
            # 如果image_url为空但有cos_key，生成预签名URL（备用方案）
            cos_service = image_service.cos_storage
            access_url = await cos_service.generate_url(image_response.cos_key, expires=expires)
            storage_type = "cos_presigned"
            expires_at = datetime.now().replace(microsecond=0) + timedelta(seconds=expires)
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    message="图片文件不可访问",
                    error_code=ErrorCode.IMAGE_NOT_FOUND,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        logger.info(
            "生成图片访问URL成功",
            extra_data={
                "image_id": image_id,
                "storage_type": storage_type,
                "expires_at": expires_at.isoformat() if expires_at else None
            },
            user_id=current_user.id,
            operation="get_image_access_url_success"
        )
        
        return StandardResponse(
            status="success",
            message="成功获取图片访问URL",
            data={
                "image_id": image_id,
                "url": access_url,
                "storage_type": storage_type,
                "expires_at": expires_at.isoformat() if expires_at else None,
                "cos_key": image_response.cos_key
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片访问URL失败",
            extra_data={
                "image_id": image_id,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取图片访问URL失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR,
                error_details={"image_id": image_id}
            ).dict()
        )


@router.get(
    "/{image_id}",
    response_model=StandardResponse,
    summary="获取图片详情",
    description="获取指定图片的详细信息"
)
async def get_image_detail(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    获取图片详情
    
    Args:
        image_id: 图片ID
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 包含图片详细信息的响应
        
    Raises:
        HTTPException: 当图片不存在时抛出异常
    """
    try:
        logger.info(
            "获取图片详情请求",
            extra_data={
                "image_id": image_id,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="get_image_detail_request"
        )
        
        # 创建服务实例
        image_service = BaseImageService(db)
        
        # 获取图片信息（使用COS URL）
        image_response = await image_service.get_image_with_cos_url(image_id, current_user.id)
        
        if not image_response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    message="图片不存在",
                    error_code=ErrorCode.IMAGE_NOT_FOUND,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        logger.info(
            "获取图片详情成功",
            extra_data={
                "image_id": image_id,
                "prompt": image_response.prompt[:50] if image_response.prompt else None
            },
            user_id=current_user.id,
            operation="get_image_detail_success"
        )
        
        return StandardResponse(
            status="success",
            message="成功获取图片详情",
            data=image_response.model_dump()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片详情失败",
            extra_data={
                "image_id": image_id,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取图片详情失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR,
                error_details={"image_id": image_id}
            ).dict()
        )


@router.delete(
    "/{image_id}",
    response_model=StandardResponse,
    summary="删除图片",
    description="删除指定的图片，包括COS存储和数据库记录"
)
async def delete_image(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    删除图片
    
    Args:
        image_id: 图片ID
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 删除结果
        
    Raises:
        HTTPException: 当删除失败时抛出异常
    """
    try:
        logger.info(
            "删除图片请求",
            extra_data={
                "image_id": image_id,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="delete_image_request"
        )
        
        # 创建服务实例
        image_service = BaseImageService(db)
        
        # 首先获取图片信息以验证所有权
        image_response = await image_service.get_generated_image_by_id(image_id, current_user.id)
        
        if not image_response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    message="图片不存在",
                    error_code=ErrorCode.IMAGE_NOT_FOUND,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        # 删除图片（包括COS存储和数据库记录）
        success = await image_service.delete_generated_image(image_id, current_user.id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    message="删除图片失败",
                    error_code=ErrorCode.INTERNAL_ERROR,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        logger.info(
            "删除图片成功",
            extra_data={"image_id": image_id},
            user_id=current_user.id,
            operation="delete_image_success"
        )
        
        return StandardResponse(
            status="success",
            message="图片删除成功",
            data={"image_id": image_id}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "删除图片失败",
            extra_data={
                "image_id": image_id,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"删除图片失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR,
                error_details={"image_id": image_id}
            ).dict()
        )