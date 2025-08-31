"""
图片搜索API端点
专门处理图片搜索相关的操作
采用薄路由、重服务的架构设计
"""

from fastapi import APIRouter, Depends
from typing import Optional

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.search_handler import ImageSearchHandler
from app.schemas.image_search import ImageSearchRequest, ImageSearchResponse
from app.schemas.common import StandardResponse
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter(prefix="/search", tags=["Image Search"])


@router.post(
    "/",
    response_model=ImageSearchResponse,
    summary="搜索图片",
    description="根据提示词搜索相关图片，支持精确匹配和语义搜索"
)
async def search_images(
    request: ImageSearchRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageSearchResponse:
    """
    搜索图片
    
    功能流程：
    1. 根据搜索查询进行提示词哈希匹配
    2. 如果找到精确匹配，直接返回
    3. 否则进行语义搜索（如果支持）
    4. 返回排序后的搜索结果
    
    Args:
        request: 图片搜索请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageSearchResponse: 搜索结果列表
        
    Raises:
        HTTPException: 当搜索失败时抛出异常
    """
    # 使用业务处理器处理搜索逻辑
    handler = ImageSearchHandler(db)
    search_result = await handler.handle_search_images(
        query=request.prompt,
        user_id=str(current_user.id),
        limit=request.limit,
        match_threshold=request.match_threshold
    )
    
    # 返回标准化响应
    return ImageSearchResponse(
        success=search_result["success"],
        results=search_result["results"],
        total=search_result["total"],
        error=None
    )


@router.post(
    "/similar",
    response_model=ImageSearchResponse,
    summary="以图搜图",
    description="根据指定图片搜索相似的图片"
)
async def search_similar_images(
    image_id: str,
    limit: int = 10,
    similarity_threshold: float = 0.7,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageSearchResponse:
    """
    以图搜图 - 根据指定图片搜索相似的图片
    
    功能流程：
    1. 获取指定图片的信息
    2. 使用图片的提示词进行相似度搜索
    3. 返回排序后的相似图片列表
    
    Args:
        image_id: 参考图片ID
        limit: 返回结果数量限制
        similarity_threshold: 相似度阈值
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageSearchResponse: 相似图片列表
        
    Raises:
        HTTPException: 当搜索失败时抛出异常
    """
    # 使用业务处理器处理以图搜图逻辑
    handler = ImageSearchHandler(db)
    search_result = await handler.handle_search_similar_images(
        image_id=image_id,
        user_id=str(current_user.id),
        limit=limit,
        similarity_threshold=similarity_threshold
    )
    
    # 返回标准化响应
    return ImageSearchResponse(
        success=search_result["success"],
        results=search_result["results"],
        total=search_result["total"],
        error=None
    )


@router.get(
    "/statistics",
    summary="获取搜索统计信息",
    description="返回用户的图片搜索统计信息"
)
async def get_search_statistics(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    获取搜索统计信息
    
    Args:
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 包含统计信息的响应
    """
    # 使用业务处理器处理统计信息获取逻辑
    handler = ImageSearchHandler(db)
    statistics = await handler.handle_get_search_statistics(
        user_id=str(current_user.id)
    )
    
    # 返回标准化响应
    return StandardResponse(
        status="success",
        message="成功获取搜索统计信息",
        data=statistics
    )
