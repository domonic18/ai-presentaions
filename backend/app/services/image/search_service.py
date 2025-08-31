"""
图片搜索服务 - 处理图片搜索相关的业务逻辑
使用MetaInsight提供商进行搜索
"""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.services.image.search.providers import MetaInsightProvider
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageSearchService:
    """图片搜索服务 - 处理图片搜索相关的业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.search_provider = MetaInsightProvider(db)
        self.cos_storage = COSStorage()
    
    async def search_images(
        self, 
        query: str, 
        user_id: str,
        limit: int = 10,
        match_threshold: int = 70
    ) -> Dict[str, Any]:
        """
        搜索图片 - 仅使用MetaInsight搜索
        
        Args:
            query: 搜索查询文本
            user_id: 用户ID
            limit: 返回结果数量
            match_threshold: 匹配阈值
            
        Returns:
            Dict: 搜索结果
        """
        try:
            logger.info(
                "开始图片搜索",
                extra_data={
                    "query": query[:100],
                    "limit": limit,
                    "match_threshold": match_threshold,
                    "confidence_threshold": match_threshold / 100.0,
                    "user_id": user_id
                },
                user_id=user_id,
                operation="search_images_start"
            )
            
            # 使用MetaInsight提供商搜索
            search_results = await self.search_provider.search(
                query=query,
                user_id=user_id,
                limit=limit,
                confidence_threshold=match_threshold / 100.0
            )
            
            # 处理搜索结果，生成访问URL
            processed_results = []
            for result in search_results:
                # 获取完整的图片信息
                image = await self.repository.get_image_by_id(result.image_id)
                if not image:
                    logger.warning(
                        "未找到图片记录",
                        extra_data={
                            "image_id": result.image_id
                        },
                        user_id=user_id
                    )
                    continue
                    
                # 转换为兼容格式
                converted_result = {
                    "image": image,
                    "score": result.score,
                    "match_type": result.match_type,
                    "confidence": result.confidence
                }
                processed_result = await self._process_search_result(converted_result)
                processed_results.append(processed_result)
            
            logger.info(
                "图片搜索完成",
                extra_data={
                    "query": query[:100],
                    "total_results": len(processed_results)
                },
                user_id=user_id,
                operation="search_images_complete"
            )
            
            return {
                "success": True,
                "query": query,
                "results": processed_results,
                "total": len(processed_results),
                "has_more": len(processed_results) >= limit
            }
            
        except Exception as e:
            logger.error(
                "图片搜索失败",
                extra_data={
                    "query": query[:100],
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                operation="search_images_failed"
            )
            
            return {
                "success": False,
                "query": query,
                "results": [],
                "total": 0,
                "has_more": False,
                "error": str(e)
            }
    
    
    async def _process_search_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理搜索结果，生成前端需要的格式"""
        image = result["image"]
        
        # 生成访问URL
        access_url = ""
        if image.cos_key:
            access_url = await self.cos_storage.generate_url(image.cos_key)
        
        return {
            "id": image.id,
            "url": access_url,
            "cos_key": image.cos_key,
            "prompt": image.prompt,
            "model_name": image.model_name,
            "width": image.width,
            "height": image.height,
            "file_size": image.file_size,
            "mime_type": image.mime_type,
            "created_at": image.created_at.isoformat() if image.created_at else None,
            "score": result.get("score", 0),
            "match_type": result.get("match_type", "unknown"),
            "confidence": result.get("confidence", 0.0),
            "storage_type": "cos" if image.cos_key else "local",
            "is_cos_stored": bool(image.cos_key)
        }
    
    async def search_similar_images(
        self,
        image_id: str,
        user_id: str,
        limit: int = 10,
        match_threshold: int = 70
    ) -> Dict[str, Any]:
        """
        以图搜图 - 使用MetaInsight搜索相似图片
        
        Args:
            image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            match_threshold: 匹配阈值
            
        Returns:
            Dict: 搜索结果
        """
        try:
            logger.info(
                "开始以图搜图",
                extra_data={
                    "image_id": image_id,
                    "limit": limit,
                    "match_threshold": match_threshold,
                    "confidence_threshold": match_threshold / 100.0,
                    "user_id": user_id
                },
                user_id=user_id,
                operation="search_similar_images_start"
            )
            
            # 使用MetaInsight提供商搜索相似图片
            search_results = await self.search_provider.search_similar(
                reference_image_id=image_id,
                user_id=user_id,
                limit=limit,
                confidence_threshold=match_threshold / 100.0
            )
            
            # 处理搜索结果，生成访问URL
            processed_results = []
            for result in search_results:
                # 获取完整的图片信息
                image = await self.repository.get_image_by_id(result.image_id)
                if not image:
                    logger.warning(
                        "未找到相似图片记录",
                        extra_data={
                            "image_id": result.image_id
                        },
                        user_id=user_id
                    )
                    continue
                    
                # 转换为兼容格式
                converted_result = {
                    "image": image,
                    "score": result.score,
                    "match_type": result.match_type,
                    "confidence": result.confidence
                }
                processed_result = await self._process_search_result(converted_result)
                processed_results.append(processed_result)
            
            logger.info(
                "以图搜图完成",
                extra_data={
                    "image_id": image_id,
                    "total_results": len(processed_results)
                },
                user_id=user_id,
                operation="search_similar_images_complete"
            )
            
            return {
                "success": True,
                "reference_image_id": image_id,
                "results": processed_results,
                "total": len(processed_results),
                "has_more": len(processed_results) >= limit
            }
            
        except Exception as e:
            logger.error(
                "以图搜图失败",
                extra_data={
                    "image_id": image_id,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                operation="search_similar_images_failed"
            )
            
            return {
                "success": False,
                "reference_image_id": image_id,
                "results": [],
                "total": 0,
                "has_more": False,
                "error": str(e)
            }

    async def get_search_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取搜索统计信息"""
        try:
            stats = await self.search_provider.get_meta_insight_statistics(user_id)
            return {
                "success": True,
                "statistics": stats
            }
        except Exception as e:
            logger.error(
                "获取搜索统计信息失败",
                extra_data={
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id
            )
            return {
                "success": False,
                "error": str(e),
                "statistics": {}
            }