"""
图片搜索API端点
专门处理图片搜索相关的操作
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from datetime import datetime

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.intelligent_search import IntelligentImageSearchService
from app.schemas.image_search import (
    ImageSearchRequest,
    ImageSearchResponse,
    ImageSearchResult
)
from app.schemas.common import StandardResponse, ErrorCode, ErrorResponse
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
    start_time = datetime.now()
    
    try:
        logger.info(
            "图片搜索请求",
            extra_data={
                "prompt": request.prompt[:100],
                "model_name": request.model_name,
                "limit": request.limit,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="image_search_request"
        )
        
        # 创建搜索服务实例
        search_service = IntelligentImageSearchService(db)
        
        # 执行搜索
        search_results = await search_service.search_existing_images(
            prompt=request.prompt,
            model_name=request.model_name or "dall-e-3",
            user_id=current_user.id,
            limit=request.limit
        )
        
        search_time = (datetime.now() - start_time).total_seconds()
        
        # 转换搜索结果格式
        results = []
        for result in search_results:
            search_result = ImageSearchResult(
                id=result.id,
                prompt=result.prompt,
                prompt_hash=result.prompt_hash,
                model_name=result.model_name,
                width=result.width,
                height=result.height,
                file_size=result.file_size,
                mime_type=result.mime_type,
                created_at=result.created_at,
                cos_key=result.cos_key,
                cos_bucket=result.cos_bucket,
                cos_region=result.cos_region,
                access_url=result.access_url,
                match_type="semantic",  # 根据实际匹配类型设置
                confidence=getattr(result, 'confidence', 0.8)  # 默认置信度
            )
            results.append(search_result)
        
        logger.info(
            "图片搜索成功",
            extra_data={
                "prompt": request.prompt[:100],
                "results_count": len(results),
                "search_time": search_time
            },
            user_id=current_user.id,
            operation="image_search_success"
        )
        
        return ImageSearchResponse(
            success=True,
            results=results,
            total=len(results),
            error=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        search_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "图片搜索失败",
            extra_data={
                "prompt": request.prompt[:100],
                "search_time": search_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"图片搜索失败: {str(e)}",
                error_code=ErrorCode.SEARCH_FAILED,
                error_details={
                    "query": request.prompt[:100],
                    "search_time": search_time
                }
            ).model_dump()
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
    start_time = datetime.now()
    
    try:
        logger.info(
            "以图搜图请求",
            extra_data={
                "image_id": image_id,
                "limit": limit,
                "similarity_threshold": similarity_threshold,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="search_similar_images_request"
        )
        
        # 创建搜索服务实例
        search_service = IntelligentImageSearchService(db)
        
        # 首先获取参考图片信息
        from app.services.image.service import GeneratedImageService
        image_service = GeneratedImageService(db)
        reference_image = await image_service.get_generated_image_by_id(image_id, current_user.id)
        
        if not reference_image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=ErrorResponse(
                    message="参考图片不存在",
                    error_code=ErrorCode.IMAGE_NOT_FOUND,
                    error_details={"image_id": image_id}
                ).model_dump()
            )
        
        # 使用参考图片的提示词搜索相似图片
        search_results = await search_service.search_existing_images(
            prompt=reference_image.prompt,
            model_name=reference_image.model_name,
            user_id=current_user.id,
            limit=limit + 1  # +1用于排除自身
        )
        
        # 排除参考图片自身
        filtered_results = [result for result in search_results if result.id != image_id]
        if len(filtered_results) > limit:
            filtered_results = filtered_results[:limit]
        
        search_time = (datetime.now() - start_time).total_seconds()
        
        # 转换搜索结果格式
        results = []
        for result in filtered_results:
            search_result = ImageSearchResult(
                id=result.id,
                prompt=result.prompt,
                prompt_hash=result.prompt_hash,
                model_name=result.model_name,
                width=result.width,
                height=result.height,
                file_size=result.file_size,
                mime_type=result.mime_type,
                created_at=result.created_at,
                cos_key=result.cos_key,
                cos_bucket=result.cos_bucket,
                cos_region=result.cos_region,
                access_url=result.access_url,
                match_type="visual",  # 视觉相似度搜索
                confidence=getattr(result, 'confidence', 0.8)
            )
            results.append(search_result)
        
        logger.info(
            "以图搜图成功",
            extra_data={
                "image_id": image_id,
                "results_count": len(results),
                "search_time": search_time
            },
            user_id=current_user.id,
            operation="search_similar_images_success"
        )
        
        return ImageSearchResponse(
            success=True,
            results=results,
            total=len(results),
            error=None
        )
        
    except HTTPException:
        raise
    except Exception as e:
        search_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "以图搜图失败",
            extra_data={
                "image_id": image_id,
                "search_time": search_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"以图搜图失败: {str(e)}",
                error_code=ErrorCode.SEARCH_FAILED,
                error_details={
                    "image_id": image_id,
                    "search_time": search_time
                }
            ).model_dump()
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
    try:
        logger.info(
            "获取搜索统计信息请求",
            extra_data={"user_id": current_user.id},
            user_id=current_user.id,
            operation="get_search_statistics"
        )
        
        # TODO: 实现搜索统计信息获取逻辑
        statistics = {
            "total_searches": 0,
            "successful_searches": 0,
            "avg_results_per_search": 0.0,
            "popular_search_terms": [],
            "last_search_time": None
        }
        
        logger.info(
            "获取搜索统计信息成功",
            extra_data={"statistics": statistics},
            user_id=current_user.id,
            operation="get_search_statistics_success"
        )
        
        return StandardResponse(
            status="success",
            message="成功获取搜索统计信息",
            data=statistics
        )
        
    except Exception as e:
        logger.error(
            "获取搜索统计信息失败",
            extra_data={
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取搜索统计信息失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR
            ).model_dump()
        )
