"""
智能图片检索服务 - 重构版本
集成精确搜索、语义搜索和MetaInsight等多种搜索策略
"""

import time
import hashlib
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

from .intelligent import (
    BaseSearchService, SearchResult,
    ExactSearchService, SemanticSearchService, MetaInsightService
)

logger = get_logger(__name__)


class IntelligentImageSearchService:
    """智能图片检索服务 - 重构版本"""
    
    def __init__(self, db: AsyncSession, cos_service: Optional[COSStorage] = None):
        self.db = db
        self.repository = ImageRepository(db)
        self.cos_service = cos_service or COSStorage()
        
        # 初始化各种搜索服务
        self.exact_search = ExactSearchService(db)
        self.semantic_search = SemanticSearchService(db)
        self.meta_insight = MetaInsightService(db, cos_service)
        
        self.logger = logger
    
    def _generate_prompt_hash(
        self, 
        prompt: str, 
        model_name: str, 
        width: Optional[int] = None, 
        height: Optional[int] = None
    ) -> str:
        """生成提示词哈希值"""
        hash_input = f"{prompt}|{model_name}"
        if width and height:
            hash_input += f"|{width}x{height}"
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
    
    async def search_existing_images(
        self,
        prompt: str,
        model_name: str,
        user_id: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
        limit: int = 5,
        search_strategy: str = "comprehensive"  # exact, semantic, meta_insight, comprehensive
    ) -> List[Dict[str, Any]]:
        """
        智能搜索已存在的图片 - 重构版本
        
        Args:
            prompt: 图片生成提示词
            model_name: 模型名称
            user_id: 用户ID
            width: 图片宽度
            height: 图片高度
            limit: 返回结果数量限制
            search_strategy: 搜索策略
            
        Returns:
            匹配的图片列表
        """
        start_time = time.time()
        
        try:
            self.logger.info(
                "开始智能检索图片",
                extra_data={
                    "prompt_preview": prompt[:100],
                    "model_name": model_name,
                    "user_id": user_id,
                    "search_strategy": search_strategy
                },
                operation="intelligent_search_start"
            )
            
            all_results = []
            
            # 1. 精确匹配搜索（优先级最高）
            if search_strategy in ["exact", "comprehensive"]:
                exact_results = await self.exact_search.search(
                    query=prompt,
                    user_id=user_id,
                    limit=limit,
                    model_name=model_name,
                    width=width,
                    height=height
                )
                all_results.extend(exact_results)
                
                if exact_results and search_strategy == "exact":
                    return await self._format_search_results(exact_results, "exact_only")
            
            # 2. 语义搜索（如果精确匹配不足）
            if search_strategy in ["semantic", "comprehensive"] and len(all_results) < limit:
                remaining_limit = limit - len(all_results)
                semantic_results = await self.semantic_search.search(
                    query=prompt,
                    user_id=user_id,
                    limit=remaining_limit,
                    search_scope="user_priority"
                )
                all_results.extend(semantic_results)
            
            # 3. MetaInsight搜索（如果其他搜索不足）
            if search_strategy in ["meta_insight", "comprehensive"] and len(all_results) < limit:
                remaining_limit = limit - len(all_results)
                meta_results = await self.meta_insight.search(
                    query=prompt,
                    user_id=user_id,
                    limit=remaining_limit,
                    search_type="semantic"
                )
                all_results.extend(meta_results)
            
            # 去重并按分数排序
            unique_results = self._deduplicate_results(all_results)
            unique_results.sort(key=lambda x: x.score, reverse=True)
            final_results = unique_results[:limit]
            
            duration_ms = (time.time() - start_time) * 1000
            
            self.logger.info(
                "智能检索完成",
                extra_data={
                    "total_results": len(final_results),
                    "search_strategy": search_strategy,
                    "duration_ms": duration_ms
                },
                operation="intelligent_search_complete"
            )
            
            return await self._format_search_results(final_results, search_strategy)
            
        except Exception as e:
            self.logger.error(
                "智能检索失败",
                extra_data={
                    "error": str(e),
                    "prompt": prompt[:100],
                    "user_id": user_id
                },
                exception=e,
                operation="intelligent_search_error"
            )
            return []
    
    async def search_similar_images(
        self,
        reference_image_id: str,
        user_id: str,
        limit: int = 5,
        search_strategy: str = "comprehensive"
    ) -> List[Dict[str, Any]]:
        """
        以图搜图 - 重构版本
        
        Args:
            reference_image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            search_strategy: 搜索策略
            
        Returns:
            相似图片搜索结果
        """
        start_time = time.time()
        
        try:
            self.logger.info(
                "开始以图搜图",
                extra_data={
                    "reference_image_id": reference_image_id,
                    "user_id": user_id,
                    "search_strategy": search_strategy
                },
                operation="search_similar_images_start"
            )
            
            all_results = []
            
            # 1. 精确相似搜索
            if search_strategy in ["exact", "comprehensive"]:
                exact_results = await self.exact_search.search_similar(
                    reference_image_id=reference_image_id,
                    user_id=user_id,
                    limit=limit
                )
                all_results.extend(exact_results)
            
            # 2. 语义相似搜索
            if search_strategy in ["semantic", "comprehensive"] and len(all_results) < limit:
                remaining_limit = limit - len(all_results)
                semantic_results = await self.semantic_search.search_similar(
                    reference_image_id=reference_image_id,
                    user_id=user_id,
                    limit=remaining_limit
                )
                all_results.extend(semantic_results)
            
            # 3. MetaInsight视觉搜索
            if search_strategy in ["meta_insight", "comprehensive"] and len(all_results) < limit:
                remaining_limit = limit - len(all_results)
                meta_results = await self.meta_insight.search_similar(
                    reference_image_id=reference_image_id,
                    user_id=user_id,
                    limit=remaining_limit
                )
                all_results.extend(meta_results)
            
            # 去重并按分数排序
            unique_results = self._deduplicate_results(all_results)
            unique_results.sort(key=lambda x: x.score, reverse=True)
            final_results = unique_results[:limit]
            
            duration_ms = (time.time() - start_time) * 1000
            
            self.logger.info(
                "以图搜图完成",
                extra_data={
                    "total_results": len(final_results),
                    "duration_ms": duration_ms
                },
                operation="search_similar_images_complete"
            )
            
            return await self._format_search_results(final_results, f"similar_{search_strategy}")
            
        except Exception as e:
            self.logger.error(
                "以图搜图失败",
                extra_data={
                    "reference_image_id": reference_image_id,
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="search_similar_images_error"
            )
            return []
    
    def _deduplicate_results(self, results: List[SearchResult]) -> List[SearchResult]:
        """去重搜索结果"""
        seen_ids = set()
        unique_results = []
        
        for result in results:
            if result.image_id not in seen_ids:
                seen_ids.add(result.image_id)
                unique_results.append(result)
        
        return unique_results
    
    async def _format_search_results(
        self, 
        search_results: List[SearchResult], 
        search_context: str
    ) -> List[Dict[str, Any]]:
        """格式化搜索结果 - 重构版本"""
        formatted_results = []
        
        for search_result in search_results:
            try:
                # 获取完整的图片信息
                image = await self.repository.get_image_by_id(search_result.image_id)
                if not image:
                    continue
                
                # 生成COS访问URL
                cos_url = None
                if image.cos_key:
                    cos_url = self.cos_service.generate_presigned_url(image.cos_key)
                
                # 处理日期格式化
                created_at = None
                if hasattr(image, 'created_at') and image.created_at:
                    if isinstance(image.created_at, str):
                        created_at = image.created_at
                    elif hasattr(image.created_at, 'isoformat'):
                        created_at = image.created_at.isoformat()
                    else:
                        created_at = str(image.created_at)
                
                result = {
                    "id": image.id,
                    "prompt": image.prompt,
                    "prompt_hash": getattr(image, 'prompt_hash', None),
                    "model_name": image.model_name,
                    "width": getattr(image, 'width', None),
                    "height": getattr(image, 'height', None),
                    "file_size": getattr(image, 'file_size', None),
                    "mime_type": getattr(image, 'mime_type', None),
                    "created_at": created_at,
                    "cos_key": getattr(image, 'cos_key', None),
                    "cos_bucket": getattr(image, 'cos_bucket', None),
                    "cos_region": getattr(image, 'cos_region', None),
                    "access_url": cos_url,
                    "match_type": search_result.match_type,
                    "confidence": search_result.confidence,
                    "score": search_result.score,
                    "search_context": search_context,
                    "metadata": search_result.metadata
                }
                
                formatted_results.append(result)
                
            except Exception as e:
                self.logger.warning(f"格式化图片结果失败: {e}")
                continue
        
        return formatted_results
    
    async def get_search_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取搜索统计信息 - 重构版本"""
        try:
            # 获取各种搜索服务的统计信息
            exact_stats = await self.exact_search.get_exact_match_statistics(user_id)
            semantic_stats = await self.semantic_search.get_semantic_search_statistics(user_id)
            meta_insight_stats = await self.meta_insight.get_meta_insight_statistics(user_id)
            
            # 综合统计信息
            total_images = exact_stats.get("total_user_images", 0)
            
            return {
                "total_images": total_images,
                "search_capabilities": {
                    "exact_search": {
                        "available": exact_stats.get("can_exact_search", False),
                        "searchable_images": exact_stats.get("images_with_prompt_hash", 0),
                        "percentage": exact_stats.get("exact_searchable_percentage", 0)
                    },
                    "semantic_search": {
                        "available": semantic_stats.get("can_semantic_search", False),
                        "searchable_images": semantic_stats.get("images_with_prompt", 0),
                        "percentage": semantic_stats.get("semantic_searchable_percentage", 0),
                        "thresholds": semantic_stats.get("similarity_thresholds", {})
                    },
                    "meta_insight": {
                        "available": meta_insight_stats.get("can_use_meta_insight", False),
                        "searchable_images": meta_insight_stats.get("cos_stored_images", 0),
                        "percentage": meta_insight_stats.get("meta_insight_searchable_percentage", 0),
                        "service_enabled": meta_insight_stats.get("service_enabled", False)
                    }
                },
                "storage_distribution": {
                    "cos_stored": meta_insight_stats.get("cos_stored_images", 0),
                    "local_stored": total_images - meta_insight_stats.get("cos_stored_images", 0),
                    "cos_percentage": meta_insight_stats.get("meta_insight_searchable_percentage", 0)
                },
                "search_recommendations": self._generate_search_recommendations(
                    exact_stats, semantic_stats, meta_insight_stats
                )
            }
            
        except Exception as e:
            self.logger.error(
                "获取搜索统计信息失败",
                extra_data={
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e
            )
            return {
                "total_images": 0,
                "search_capabilities": {},
                "storage_distribution": {},
                "search_recommendations": []
            }
    
    def _generate_search_recommendations(
        self, 
        exact_stats: Dict[str, Any], 
        semantic_stats: Dict[str, Any], 
        meta_insight_stats: Dict[str, Any]
    ) -> List[str]:
        """生成搜索建议"""
        recommendations = []
        
        # 基于统计数据生成建议
        if not exact_stats.get("can_exact_search", False):
            recommendations.append("建议为生成的图片添加提示词以支持精确搜索")
        
        if not semantic_stats.get("can_semantic_search", False):
            recommendations.append("建议为上传的图片添加描述信息以支持语义搜索")
        
        if not meta_insight_stats.get("service_enabled", False):
            recommendations.append("建议配置腾讯云MetaInsight服务以获得更强的搜索能力")
        elif meta_insight_stats.get("cos_stored_images", 0) == 0:
            recommendations.append("建议将图片存储到COS以使用MetaInsight高级搜索功能")
        
        cos_percentage = meta_insight_stats.get("meta_insight_searchable_percentage", 0)
        if cos_percentage < 50:
            recommendations.append("建议将更多图片迁移到COS存储以提升搜索效果")
        
        return recommendations
