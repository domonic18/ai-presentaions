"""
图片搜索服务 - 处理图片搜索相关的业务逻辑
"""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.services.image.intelligent_search import IntelligentImageSearchService
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageSearchService:
    """图片搜索服务 - 处理图片搜索相关的业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.intelligent_search = IntelligentImageSearchService(db)
        self.cos_storage = COSStorage()
    
    async def search_images(
        self, 
        query: str, 
        user_id: str,
        limit: int = 10,
        match_threshold: int = 70
    ) -> Dict[str, Any]:
        """
        搜索图片 - 支持文本搜索和智能搜索
        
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
                    "user_id": user_id
                },
                user_id=user_id,
                operation="search_images_start"
            )
            
            results = []
            
            # 首先尝试精确匹配搜索
            exact_matches = await self._search_exact_matches(query, user_id, limit)
            results.extend(exact_matches)
            
            # 如果精确匹配结果不足，进行智能搜索
            if len(results) < limit:
                remaining_limit = limit - len(results)
                semantic_results = await self._search_semantic_matches(
                    query, user_id, remaining_limit, match_threshold
                )
                results.extend(semantic_results)
            
            # 处理搜索结果，生成访问URL
            processed_results = []
            for result in results:
                processed_result = await self._process_search_result(result)
                processed_results.append(processed_result)
            
            logger.info(
                "图片搜索完成",
                extra_data={
                    "query": query[:100],
                    "total_results": len(processed_results),
                    "exact_matches": len(exact_matches),
                    "semantic_matches": len(results) - len(exact_matches)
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
                exception=e,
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
    
    async def search_similar_images(
        self, 
        image_id: str, 
        user_id: str,
        limit: int = 5,
        match_threshold: int = 75
    ) -> Dict[str, Any]:
        """
        以图搜图 - 搜索相似的图片
        
        Args:
            image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            match_threshold: 匹配阈值
            
        Returns:
            Dict: 相似图片搜索结果
        """
        try:
            logger.info(
                "开始以图搜图",
                extra_data={
                    "image_id": image_id,
                    "limit": limit,
                    "match_threshold": match_threshold,
                    "user_id": user_id
                },
                user_id=user_id,
                operation="search_similar_images_start"
            )
            
            # 获取参考图片信息
            reference_image = await self.repository.get_image_by_id(image_id)
            if not reference_image or reference_image.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="参考图片不存在或无权访问"
                )
            
            # 使用智能搜索服务进行以图搜图
            similar_results = await self.intelligent_search.search_similar_images(
                reference_image_id=image_id,
                user_id=user_id,
                limit=limit,
                search_strategy="comprehensive"
            )
            
            # 处理搜索结果
            processed_results = []
            for result in similar_results:
                # 将智能搜索返回的字典格式转换为兼容格式
                converted_result = {
                    "image": await self.repository.get_image_by_id(result["id"]),
                    "score": result.get("score", 0),
                    "match_type": result.get("match_type", "semantic"),
                    "confidence": result.get("confidence", 0.0)
                }
                processed_result = await self._process_search_result(converted_result)
                processed_results.append(processed_result)
            
            logger.info(
                "以图搜图完成",
                extra_data={
                    "image_id": image_id,
                    "total_results": len(processed_results),
                    "reference_prompt": reference_image.prompt[:50] if reference_image.prompt else ""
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
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(
                "以图搜图失败",
                extra_data={
                    "image_id": image_id,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                exception=e,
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
    
    async def _search_exact_matches(
        self, 
        query: str, 
        user_id: str, 
        limit: int
    ) -> List[Dict[str, Any]]:
        """精确匹配搜索"""
        try:
            # 使用提示词哈希进行精确匹配
            import hashlib
            prompt_hash = hashlib.sha256(query.encode()).hexdigest()
            
            exact_matches = await self.repository.search_by_prompt_hash(
                prompt_hash, user_id, limit
            )
            
            results = []
            for image in exact_matches:
                results.append({
                    "image": image,
                    "score": 100,  # 精确匹配分数为100
                    "match_type": "exact",
                    "confidence": 1.0
                })
            
            return results
            
        except Exception as e:
            logger.warning(
                "精确匹配搜索失败",
                extra_data={
                    "query": query[:100],
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                exception=e
            )
            return []
    
    async def _search_semantic_matches(
        self, 
        query: str, 
        user_id: str, 
        limit: int,
        match_threshold: int
    ) -> List[Dict[str, Any]]:
        """语义匹配搜索"""
        try:
            semantic_results = await self.intelligent_search.search_existing_images(
                prompt=query,
                model_name="",  # 不限制模型
                user_id=user_id,
                limit=limit,
                search_strategy="semantic"
            )
            
            results = []
            for result in semantic_results:
                # 过滤低置信度结果
                confidence = result.get("confidence", 0.0)
                if confidence * 100 < match_threshold:
                    continue
                    
                # 获取完整的图片信息
                image = await self.repository.get_image_by_id(result["id"])
                if image:
                    results.append({
                        "image": image,
                        "score": result.get("score", 0),
                        "match_type": result.get("match_type", "semantic"),
                        "confidence": confidence
                    })
            
            return results
            
        except Exception as e:
            logger.warning(
                "语义匹配搜索失败",
                extra_data={
                    "query": query[:100],
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                exception=e
            )
            return []
    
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
    
    async def get_search_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取搜索统计信息"""
        try:
            stats = await self.intelligent_search.get_search_statistics(user_id)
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
                user_id=user_id,
                exception=e
            )
            return {
                "success": False,
                "error": str(e),
                "statistics": {}
            }