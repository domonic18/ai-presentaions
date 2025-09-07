"""
腾讯云MetaInsight搜索提供商
提供高级语义搜索和图像理解能力
"""

import time
import json
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.services.image.storage.cos_storage import COSStorage
from app.core.config import settings
from app.core.logging import get_logger

from .base import BaseSearchProvider, SearchResult
from .meta_insight_client import MetaInsightAPIClient

logger = get_logger(__name__)


class MetaInsightProvider(BaseSearchProvider):
    """腾讯云MetaInsight搜索提供商"""
    
    def __init__(self, db: AsyncSession, cos_service: Optional[COSStorage] = None):
        super().__init__(db)
        self.repository = ImageRepository(db)
        self.cos_service = cos_service or COSStorage()
        
        # MetaInsight配置
        self.region = settings.cos_region
        self.bucket = settings.cos_bucket
        self.enabled = self._check_meta_insight_availability()
        
        # 搜索配置
        self.default_confidence_threshold = settings.meta_insight_default_threshold / 100.0
        self.max_results = settings.meta_insight_max_results
        
        # 初始化API客户端
        self.api_client = MetaInsightAPIClient() if self.enabled else None
    
    def _check_meta_insight_availability(self) -> bool:
        """检查MetaInsight服务是否可用"""
        try:
            # 检查必要的配置项
            if not settings.cos_secret_id:
                logger.warning("MetaInsight配置缺失: cos_secret_id")
                return False
            
            if not settings.cos_secret_key:
                logger.warning("MetaInsight配置缺失: cos_secret_key")
                return False
                
            if not settings.cos_region:
                logger.warning("MetaInsight配置缺失: cos_region")
                return False
                
            if not settings.cos_bucket:
                logger.warning("MetaInsight配置缺失: cos_bucket")
                return False
            
            if not settings.meta_insight_dataset_name:
                logger.warning("MetaInsight配置缺失: meta_insight_dataset_name")
                return False
            
            logger.info("MetaInsight服务配置检查通过")
            return True
            
        except Exception as e:
            logger.error(f"MetaInsight服务配置检查失败: {e}")
            return False
    
    async def search(
        self,
        query: str,
        user_id: str,
        limit: int = 10,
        confidence_threshold: Optional[float] = None,
        search_type: str = "semantic",  # semantic, visual, hybrid
        **kwargs
    ) -> List[SearchResult]:
        """
        基于MetaInsight的语义搜索
        
        Args:
            query: 搜索查询
            user_id: 用户ID
            limit: 返回结果数量
            confidence_threshold: 置信度阈值
            search_type: 搜索类型
            **kwargs: 其他参数
            
        Returns:
            MetaInsight搜索结果
        """
        start_time = time.time()
        
        try:
            if not self.enabled:
                logger.warning("MetaInsight服务不可用，返回空结果")
                return []
            
            self._validate_search_params(query, user_id, limit)
            
            if confidence_threshold is None:
                confidence_threshold = self.default_confidence_threshold
            
            self.logger.info(
                "开始MetaInsight搜索",
                extra_data={
                    "query": query[:100],
                    "user_id": user_id,
                    "search_type": search_type,
                    "confidence_threshold": confidence_threshold
                },
                operation="meta_insight_search_start"
            )
            
            # 调用MetaInsight API进行图像搜索（基于文本描述）
            api_results = await self.api_client.search_by_text(
                text=query,
                limit=limit,
                match_threshold=int(confidence_threshold * 100),
                preprocess_strategy="smart_truncate"  # 使用智能截断策略
            )
            
            # 转换API结果为内部格式
            results = await self._convert_api_results_to_search_results(api_results, search_type)
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "MetaInsight", query, user_id, len(results), duration_ms
            )
            
            return results
            
        except Exception as e:
            self.logger.error(
                "MetaInsight搜索失败",
                extra_data={
                    "query": query[:100],
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="meta_insight_search_error"
            )
            return []
    
    async def search_similar(
        self,
        reference_image_id: str,
        user_id: str,
        limit: int = 5,
        confidence_threshold: Optional[float] = None,
        **kwargs
    ) -> List[SearchResult]:
        """
        基于MetaInsight的以图搜图
        
        Args:
            reference_image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            confidence_threshold: 置信度阈值
            **kwargs: 其他参数
            
        Returns:
            相似图片搜索结果
        """
        start_time = time.time()
        
        try:
            if not self.enabled:
                logger.warning("MetaInsight服务不可用，返回空结果")
                return []
            
            self._validate_search_params(user_id=user_id, limit=limit)
            
            # 获取参考图片信息
            reference_image = await self.repository.get_image_by_id(reference_image_id)
            if not reference_image:
                return []
            
            # 检查用户权限
            if reference_image.user_id != user_id:
                return []
            
            if not reference_image.cos_key:
                self.logger.warning(
                    "参考图片未存储在COS中，无法进行MetaInsight搜索",
                    extra_data={"reference_image_id": reference_image_id}
                )
                return []
            
            # 构建COS URI
            cos_uri = self.api_client._build_cos_uri(reference_image.cos_key)
            
            # 调用MetaInsight API进行以图搜图
            api_results = await self.api_client.search_by_image(
                image_uri=cos_uri,
                limit=limit,
                match_threshold=int(confidence_threshold * 100)
            )
            
            # 转换API结果为内部格式
            results = await self._convert_api_results_to_search_results(api_results, "visual")
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "MetaInsight相似", None, user_id, len(results), duration_ms
            )
            
            return results
            
        except Exception as e:
            self.logger.error(
                "MetaInsight相似搜索失败",
                extra_data={
                    "reference_image_id": reference_image_id,
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="meta_insight_similar_search_error"
            )
            return []
    
    async def _convert_api_results_to_search_results(
        self,
        api_results: List[Dict[str, Any]],
        search_type: str
    ) -> List[SearchResult]:
        """
        将MetaInsight API结果转换为内部SearchResult格式
        
        Args:
            api_results: MetaInsight API返回的结果
            search_type: 搜索类型
            
        Returns:
            转换后的SearchResult列表
        """
        search_results = []
        
        for api_result in api_results:
            try:
                # 从COS URI中提取COS key
                cos_uri = api_result.get("URI", "")
                cos_key = self._extract_cos_key_from_uri(cos_uri)
                
                if not cos_key:
                    logger.warning(f"无法从URI中提取COS key: {cos_uri}")
                    continue
                
                # 根据COS key查找对应的图片记录
                image = await self.repository.get_image_by_cos_key(cos_key)
                if not image:
                    logger.warning(f"未找到COS key对应的图片记录: {cos_key}")
                    continue
                
                # 获取分数并转换为0-1范围的置信度
                score = api_result.get("Score", 0)
                confidence = score / 100.0 if score > 0 else 0.0
                
                # 创建SearchResult对象
                search_result = SearchResult(
                    image_id=image.id,
                    score=score,
                    match_type=f"meta_insight_{search_type}",
                    confidence=confidence,
                    metadata={
                        "cos_uri": cos_uri,
                        "cos_key": cos_key,
                        "search_type": search_type,
                        "api_score": score,
                        "real_api": True
                    }
                )
                
                search_results.append(search_result)
                
            except Exception as e:
                logger.error(
                    f"转换API结果失败: {e}",
                    extra_data={
                        "api_result": api_result,
                        "search_type": search_type
                    }
                )
                continue
        
        # 按分数排序
        search_results.sort(key=lambda x: x.score, reverse=True)
        
        return search_results
    
    def _extract_cos_key_from_uri(self, cos_uri: str) -> Optional[str]:
        """
        从COS URI中提取COS key
        
        Args:
            cos_uri: COS URI，格式如 cos://bucket-appid/path/to/file
            
        Returns:
            提取的COS key
        """
        try:
            if not cos_uri.startswith("cos://"):
                return None
            
            # 移除 cos:// 前缀
            path = cos_uri[6:]
            
            # 分割bucket和key部分
            if "/" not in path:
                return None
            
            # 第一个/后面的就是key
            first_slash_index = path.index("/")
            cos_key = path[first_slash_index + 1:]
            
            return cos_key if cos_key else None
            
        except Exception as e:
            logger.error(f"提取COS key失败: {e}", extra_data={"cos_uri": cos_uri})
            return None
    
    async def _simulate_meta_insight_search(
        self,
        query: str,
        user_id: str,
        limit: int,
        confidence_threshold: float,
        search_type: str
    ) -> List[SearchResult]:
        """
        模拟MetaInsight搜索（待替换为真实API）
        
        TODO: 集成腾讯云MetaInsight SDK
        - 安装qcloud-cos-python SDK
        - 调用MetaInsight语义搜索API
        - 处理返回结果并转换为SearchResult格式
        """
        try:
            # 获取用户的COS存储图片
            cos_images = await self.repository.get_cos_stored_images(user_id, 0, 200)
            
            if not cos_images:
                return []
            
            # 模拟语义匹配分析
            results = []
            for image in cos_images:
                # 模拟MetaInsight语义分析结果
                mock_confidence = self._mock_semantic_analysis(query, image.prompt or "")
                
                if mock_confidence >= confidence_threshold:
                    # 根据搜索类型调整分数
                    adjusted_score = self._adjust_score_by_search_type(
                        mock_confidence, search_type
                    )
                    
                    result = SearchResult(
                        image_id=image.id,
                        score=adjusted_score * 100,
                        match_type=f"meta_insight_{search_type}",
                        confidence=mock_confidence,
                        metadata={
                            "search_type": search_type,
                            "cos_key": image.cos_key,
                            "mock_analysis": True,
                            "semantic_tags": self._extract_mock_tags(image.prompt or "")
                        }
                    )
                    results.append(result)
            
            # 按分数排序
            results.sort(key=lambda x: x.score, reverse=True)
            
            return results[:limit]
            
        except Exception as e:
            self.logger.error(f"模拟MetaInsight搜索失败: {e}")
            return []
    
    async def _simulate_meta_insight_visual_search(
        self,
        reference_image,
        user_id: str,
        limit: int,
        confidence_threshold: Optional[float]
    ) -> List[SearchResult]:
        """
        模拟MetaInsight视觉搜索（待替换为真实API）
        
        TODO: 集成腾讯云MetaInsight视觉搜索API
        - 调用以图搜图API
        - 分析图像特征和相似度
        - 返回相似图片结果
        """
        try:
            if confidence_threshold is None:
                confidence_threshold = self.default_confidence_threshold
            
            # 获取其他COS存储图片
            cos_images = await self.repository.get_cos_stored_images(user_id, 0, 200)
            
            results = []
            for image in cos_images:
                if image.id == reference_image.id:
                    continue  # 排除参考图片本身
                
                # 模拟视觉相似度分析
                mock_similarity = self._mock_visual_similarity(reference_image, image)
                
                if mock_similarity >= confidence_threshold:
                    result = SearchResult(
                        image_id=image.id,
                        score=mock_similarity * 100,
                        match_type="meta_insight_visual",
                        confidence=mock_similarity,
                        metadata={
                            "reference_image_id": reference_image.id,
                            "visual_similarity": mock_similarity,
                            "mock_analysis": True,
                            "comparison_features": self._extract_mock_visual_features(image)
                        }
                    )
                    results.append(result)
            
            # 按相似度排序
            results.sort(key=lambda x: x.score, reverse=True)
            
            return results[:limit]
            
        except Exception as e:
            self.logger.error(f"模拟MetaInsight视觉搜索失败: {e}")
            return []
    
    def _mock_semantic_analysis(self, query: str, prompt: str) -> float:
        """模拟语义分析（临时实现）"""
        try:
            if not query or not prompt:
                return 0.0
            
            # 简单的关键词匹配分析
            query_words = set(query.lower().split())
            prompt_words = set(prompt.lower().split())
            
            if not query_words or not prompt_words:
                return 0.0
            
            # 计算交集比例
            intersection = len(query_words.intersection(prompt_words))
            union = len(query_words.union(prompt_words))
            
            base_similarity = intersection / union if union > 0 else 0.0
            
            # 添加一些随机性模拟AI分析
            import random
            ai_boost = random.uniform(0.1, 0.3) if base_similarity > 0 else 0
            
            return min(base_similarity + ai_boost, 1.0)
            
        except Exception:
            return 0.0
    
    def _mock_visual_similarity(self, image1, image2) -> float:
        """模拟视觉相似度分析（临时实现）"""
        try:
            # 基于图片属性的相似度估算
            similarity_factors = []
            
            # 尺寸相似度
            if image1.width and image2.width and image1.height and image2.height:
                size_diff = abs(image1.width * image1.height - image2.width * image2.height)
                max_size = max(image1.width * image1.height, image2.width * image2.height)
                size_similarity = 1 - (size_diff / max_size) if max_size > 0 else 0
                similarity_factors.append(size_similarity)
            
            # 文件类型相似度
            if image1.mime_type == image2.mime_type:
                similarity_factors.append(0.1)
            
            # 提示词相似度（如果有）
            if image1.prompt and image2.prompt:
                text_similarity = self._mock_semantic_analysis(image1.prompt, image2.prompt)
                similarity_factors.append(text_similarity * 0.5)
            
            # 添加随机视觉特征相似度
            import random
            visual_similarity = random.uniform(0.3, 0.9)
            similarity_factors.append(visual_similarity)
            
            # 计算平均相似度
            final_similarity = sum(similarity_factors) / len(similarity_factors) if similarity_factors else 0.0
            
            return min(final_similarity, 1.0)
            
        except Exception:
            return 0.0
    
    def _adjust_score_by_search_type(self, base_score: float, search_type: str) -> float:
        """根据搜索类型调整分数"""
        adjustments = {
            "semantic": 1.0,      # 语义搜索基准
            "visual": 0.9,        # 视觉搜索稍低
            "hybrid": 1.1         # 混合搜索稍高
        }
        
        return base_score * adjustments.get(search_type, 1.0)
    
    def _extract_mock_tags(self, prompt: str) -> List[str]:
        """提取模拟语义标签"""
        if not prompt:
            return []
        
        # 简单的关键词提取
        common_tags = ['人物', '风景', '动物', '建筑', '艺术', '抽象', '色彩', '光影']
        words = prompt.lower().split()
        
        tags = []
        for word in words[:5]:  # 取前5个词
            if len(word) > 2:
                tags.append(word)
        
        # 添加一些通用标签
        import random
        tags.extend(random.sample(common_tags, min(3, len(common_tags))))
        
        return tags[:8]  # 最多返回8个标签
    
    def _extract_mock_visual_features(self, image) -> Dict[str, Any]:
        """提取模拟视觉特征"""
        import random
        
        return {
            "dominant_colors": random.sample(['红色', '蓝色', '绿色', '黄色', '紫色'], 3),
            "composition": random.choice(['中心构图', '三分构图', '对称构图', '自由构图']),
            "lighting": random.choice(['自然光', '人工光', '背光', '侧光']),
            "style": random.choice(['写实', '抽象', '印象派', '现代']),
            "complexity": random.uniform(0.3, 0.9)
        }
    
    async def get_meta_insight_statistics(self, user_id: str) -> Dict[str, Any]:
        """
        获取MetaInsight统计信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            统计信息
        """
        try:
            # 获取COS存储的图片数量
            cos_images_count = await self.repository.count_cos_stored_images(user_id)
            
            # 获取用户图片总数
            total_images = await self.repository.count_user_images(user_id)
            
            # 计算MetaInsight可搜索的比例
            meta_insight_percentage = (
                (cos_images_count / total_images * 100) 
                if total_images > 0 else 0
            )
            
            return {
                "service_enabled": self.enabled,
                "total_images": total_images,
                "cos_stored_images": cos_images_count,
                "meta_insight_searchable_percentage": round(meta_insight_percentage, 2),
                "can_use_meta_insight": self.enabled and cos_images_count > 0,
                "service_region": self.region,
                "confidence_threshold": self.default_confidence_threshold,
                "max_results": self.max_results
            }
            
        except Exception as e:
            self.logger.error(
                "获取MetaInsight统计失败",
                extra_data={
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e
            )
            return {
                "service_enabled": False,
                "total_images": 0,
                "cos_stored_images": 0,
                "meta_insight_searchable_percentage": 0,
                "can_use_meta_insight": False,
                "service_region": "",
                "confidence_threshold": 0,
                "max_results": 0
            }
    
    async def health_check(self) -> Dict[str, Any]:
        """MetaInsight服务健康检查"""
        try:
            if not self.enabled or not self.api_client:
                return {
                    "status": "disabled",
                    "enabled": False,
                    "region": self.region,
                    "bucket": self.bucket,
                    "timestamp": time.time(),
                    "error": "服务未启用或配置不完整"
                }
            
            # 检查API连通性
            api_healthy = await self.api_client.health_check()
            
            return {
                "status": "healthy" if api_healthy else "error",
                "enabled": self.enabled,
                "api_healthy": api_healthy,
                "region": self.region,
                "bucket": self.bucket,
                "dataset_name": settings.meta_insight_dataset_name,
                "timestamp": time.time(),
                "version": "1.0.0",
                "features": {
                    "semantic_search": True,
                    "visual_search": True,
                    "hybrid_search": False,  # 当前不支持混合搜索
                    "batch_analysis": False  # 未来功能
                }
            }
            
        except Exception as e:
            self.logger.error(f"MetaInsight健康检查失败: {e}")
            return {
                "status": "error",
                "enabled": False,
                "error": str(e),
                "timestamp": time.time()
            }