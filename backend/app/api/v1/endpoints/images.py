"""
图片管理API端点
专门处理图片的基础管理操作（列表、详情、删除、URL获取）
采用薄路由、重服务的架构设计
"""
from fastapi import APIRouter, Depends, Query
from typing import Optional

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.management_handler import ImageManagementHandler
from app.schemas.common import StandardResponse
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
        StandardResponse: 包含图片列表和分页信息的响应
    """
    # 使用业务处理器处理列表逻辑
    handler = ImageManagementHandler(db)
    list_result = await handler.handle_list_images(
        user_id=str(current_user.id),
        skip=skip,
        limit=limit
    )
    
    # 返回标准化响应
    return StandardResponse(
        status="success",
        message=f"成功获取 {len(list_result['items'])} 张图片",
        data=list_result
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
        StandardResponse: 包含图片访问URL的响应
    """
    # 使用业务处理器处理URL获取逻辑
    handler = ImageManagementHandler(db)
    url_result = await handler.handle_get_image_access_url(
        image_id=image_id,
        user_id=str(current_user.id),
        expires=expires
    )
    
    # 返回标准化响应
    return StandardResponse(
        status="success",
        message="成功获取图片访问URL",
        data=url_result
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
    # 使用业务处理器处理详情获取逻辑
    handler = ImageManagementHandler(db)
    image_detail = await handler.handle_get_image_detail(
        image_id=image_id,
        user_id=str(current_user.id)
    )
    
    # 返回标准化响应
    return StandardResponse(
        status="success",
        message="成功获取图片详情",
        data=image_detail.model_dump()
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
    # 使用业务处理器处理删除逻辑
    handler = ImageManagementHandler(db)
    await handler.handle_delete_image(
        image_id=image_id,
        user_id=str(current_user.id)
    )
    
    # 返回标准化响应
    return StandardResponse(
        status="success",
        message="图片删除成功",
        data={"image_id": image_id}
    )