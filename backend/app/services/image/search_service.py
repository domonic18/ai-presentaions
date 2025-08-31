"""
图片搜索服务 - 处理图片搜索相关的业务逻辑
使用MetaInsight提供商进行搜索
"""

from typing import List, Dict, Any, Optional
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.image.search.providers import MetaInsightProvider
from app.services.image.base_service import BaseImageService


class ImageSearchService(BaseImageService):
    """图片搜索服务 - 处理图片搜索相关的业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.search_provider = MetaInsightProvider(db)
    
    async def execute_core_operation(self, *args, **kwargs) -> Dict[str, Any]:
        """执行核心业务操作 - 搜索图片的默认实现"""
        # 默认实现调用search_images方法
        query = kwargs.get('query', '')
        user_id = kwargs.get('user_id', '')
        limit = kwargs.get('limit', 10)
        match_threshold = kwargs.get('match_threshold', 70)
        
        return await self.search_images(query, user_id, limit, match_threshold)
    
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
                image = await self._get_image_by_id(result.image_id)
                if not image:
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
            
            return {
                "success": True,
                "query": query,
                "results": processed_results,
                "total": len(processed_results),
                "has_more": len(processed_results) >= limit
            }
            
        except Exception as e:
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
                image = await self._get_image_by_id(result.image_id)
                if not image:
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
            
            return {
                "success": True,
                "reference_image_id": image_id,
                "results": processed_results,
                "total": len(processed_results),
                "has_more": len(processed_results) >= limit
            }
            
        except Exception as e:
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
            return {
                "success": False,
                "error": str(e),
                "statistics": {}
            }