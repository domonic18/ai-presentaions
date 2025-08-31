"""
图片搜索业务处理器
处理图片搜索相关的业务逻辑，提供统一的错误处理和日志记录
"""

from typing import List, Dict, Any
from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.image.search_service import ImageSearchService
from app.services.image.management_service import ManagementService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper
from app.schemas.image_search import ImageSearchResult
from app.schemas.common import ErrorResponse, ErrorCode


class ImageSearchHandler:
    """图片搜索业务处理器"""

    def __init__(self, db: AsyncSession):
        """
        初始化处理器

        Args:
            db: 数据库会话
        """
        self.db = db
        self.search_service = ImageSearchService(db)
        self.image_service = ManagementService(db)

    async def handle_search_images(
        self,
        query: str,
        user_id: str,
        limit: int = 10,
        match_threshold: int = 70
    ) -> Dict[str, Any]:
        """
        处理图片搜索请求

        Args:
            query: 搜索查询文本
            user_id: 用户ID
            limit: 返回结果数量
            match_threshold: 匹配阈值

        Returns:
            Dict[str, Any]: 搜索结果
        """
        start_time = datetime.now()

        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="图片搜索",
                user_id=user_id,
                extra_data={
                    "prompt": query[:100],
                    "limit": limit,
                    "match_threshold": match_threshold
                }
            )

            # 执行搜索
            search_result = await self.search_service.search_images(
                query=query,
                user_id=user_id,
                limit=limit,
                match_threshold=match_threshold
            )

            # 从服务返回的结果中提取图片列表
            search_results = search_result.get("results", [])

            search_time = (datetime.now() - start_time).total_seconds()

            # 转换搜索结果格式
            results = self._convert_search_results(search_results, user_id)

            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="图片搜索",
                user_id=user_id,
                start_time=start_time,
                result_data={
                    "prompt": query[:100],
                    "results_count": len(results),
                    "search_time": search_time
                }
            )

            return {
                "success": True,
                "results": results,
                "total": len(results),
                "search_time": search_time
            }

        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="图片搜索",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={
                    "query": query[:100],
                    "limit": limit,
                    "match_threshold": match_threshold
                }
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="图片搜索",
                user_id=user_id,
                extra_data={
                    "query": query[:100],
                    "limit": limit,
                    "match_threshold": match_threshold
                },
                start_time=start_time
            )

    async def handle_search_similar_images(
        self,
        image_id: str,
        user_id: str,
        limit: int = 10,
        similarity_threshold: float = 0.7
    ) -> Dict[str, Any]:
        """
        处理以图搜图请求

        Args:
            image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            similarity_threshold: 相似度阈值

        Returns:
            Dict[str, Any]: 相似图片搜索结果
        """
        start_time = datetime.now()

        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="以图搜图",
                user_id=user_id,
                extra_data={
                    "image_id": image_id,
                    "limit": limit,
                    "similarity_threshold": similarity_threshold
                }
            )

            # 首先获取参考图片信息（使用COS URL）
            reference_image = await self.image_service.get_image_with_cos_url(image_id, user_id)

            if not reference_image:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=ErrorResponse(
                        message="参考图片不存在",
                        error_code=ErrorCode.IMAGE_NOT_FOUND,
                        error_details={"image_id": image_id}
                    ).model_dump()
                )

            # 使用以图搜图功能
            search_result = await self.search_service.search_similar_images(
                image_id=image_id,
                user_id=user_id,
                limit=limit,
                match_threshold=int(similarity_threshold * 100)
            )

            # 从服务返回的结果中提取图片列表
            search_results = search_result.get("results", [])

            search_time = (datetime.now() - start_time).total_seconds()

            # 转换搜索结果格式
            results = self._convert_search_results(search_results, user_id, default_match_type="visual")

            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="以图搜图",
                user_id=user_id,
                start_time=start_time,
                result_data={
                    "image_id": image_id,
                    "results_count": len(results),
                    "search_time": search_time
                }
            )

            return {
                "success": True,
                "results": results,
                "total": len(results),
                "search_time": search_time
            }

        except HTTPException:
            raise
        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="以图搜图",
                error=e,
                user_id=user_id,
                start_time=start_time,
                extra_data={
                    "image_id": image_id,
                    "limit": limit,
                    "similarity_threshold": similarity_threshold
                }
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="以图搜图",
                user_id=user_id,
                extra_data={
                    "image_id": image_id,
                    "limit": limit,
                    "similarity_threshold": similarity_threshold
                },
                start_time=start_time
            )

    async def handle_get_search_statistics(
        self,
        user_id: str
    ) -> Dict[str, Any]:
        """
        处理获取搜索统计信息请求

        Args:
            user_id: 用户ID

        Returns:
            Dict[str, Any]: 搜索统计信息
        """
        try:
            # 记录操作开始
            start_time = LoggerHelper.log_api_request(
                operation="获取搜索统计信息",
                user_id=user_id
            )

            # 获取搜索统计信息
            stats_result = await self.search_service.get_search_statistics(user_id)
            statistics = stats_result.get("statistics", {})

            # 记录操作成功
            LoggerHelper.log_api_success(
                operation="获取搜索统计信息",
                user_id=user_id,
                start_time=start_time,
                result_data={"statistics": statistics}
            )

            return statistics

        except Exception as e:
            # 记录操作错误
            LoggerHelper.log_api_error(
                operation="获取搜索统计信息",
                error=e,
                user_id=user_id,
                start_time=datetime.now()
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取搜索统计信息",
                user_id=user_id,
                start_time=datetime.now()
            )

    def _convert_search_results(
        self,
        search_results: List[Dict[str, Any]],
        user_id: str,
        default_match_type: str = "semantic"
    ) -> List[ImageSearchResult]:
        """
        转换搜索结果格式

        Args:
            search_results: 原始搜索结果列表
            user_id: 用户ID
            default_match_type: 默认匹配类型

        Returns:
            List[ImageSearchResult]: 转换后的搜索结果列表
        """
        results = []
        for result in search_results:
            try:
                search_result = ImageSearchResult(
                    id=result.get("id"),
                    prompt=result.get("prompt"),
                    prompt_hash=result.get("prompt_hash"),
                    model_name=result.get("model_name"),
                    width=result.get("width"),
                    height=result.get("height"),
                    file_size=result.get("file_size"),
                    mime_type=result.get("mime_type"),
                    created_at=result.get("created_at"),
                    cos_key=result.get("cos_key"),
                    cos_bucket=result.get("cos_bucket"),
                    cos_region=result.get("cos_region"),
                    url=result.get("url"),
                    match_type=result.get("match_type", default_match_type),
                    confidence=result.get("confidence", 0.8)
                )
                results.append(search_result)
            except Exception as e:
                # 记录转换错误
                LoggerHelper.log_api_error(
                    operation="转换搜索结果",
                    error=e,
                    user_id=user_id,
                    start_time=datetime.now(),
                    extra_data={"result_data": result}
                )
                continue

        return results
