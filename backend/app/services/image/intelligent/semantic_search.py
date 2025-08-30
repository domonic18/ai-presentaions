"""
语义搜索服务
基于文本相似度和语义理解进行智能搜索
"""

import time
import re
from typing import List, Dict, Any, Optional, Set, Tuple
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from .base_search import BaseSearchService, SearchResult


class SemanticSearchService(BaseSearchService):
    """语义搜索服务"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.repository = ImageRepository(db)
        
        # 语义搜索配置
        self.default_similarity_threshold = 0.3
        self.user_similarity_threshold = 0.6
        self.global_similarity_threshold = 0.8
        
        # 停用词列表（中英文）
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
            '是', '的', '了', '在', '有', '和', '与', '或者', '但是', '因为', '所以', '这', '那', '这个', '那个'
        }
    
    async def search(
        self,
        query: str,
        user_id: str,
        limit: int = 10,
        similarity_threshold: Optional[float] = None,
        search_scope: str = "user_priority",  # user_only, user_priority, global
        boost_factors: Optional[Dict[str, float]] = None,
        **kwargs
    ) -> List[SearchResult]:
        """
        基于语义相似度的搜索
        
        Args:
            query: 搜索查询
            user_id: 用户ID
            limit: 返回结果数量
            similarity_threshold: 相似度阈值
            search_scope: 搜索范围
            boost_factors: 提升因子
            **kwargs: 其他参数
            
        Returns:
            语义搜索结果
        """
        start_time = time.time()
        
        try:
            self._validate_search_params(query, user_id, limit)
            
            # 设置相似度阈值
            if similarity_threshold is None:
                similarity_threshold = self.default_similarity_threshold
            
            self.logger.info(
                "开始语义搜索",
                extra_data={
                    "query": query[:100],
                    "user_id": user_id,
                    "search_scope": search_scope,
                    "similarity_threshold": similarity_threshold
                },
                operation="semantic_search_start"
            )
            
            results = []
            
            if search_scope in ["user_only", "user_priority"]:
                # 搜索用户图片
                user_results = await self._search_user_images(
                    query, user_id, limit, self.user_similarity_threshold, boost_factors
                )
                results.extend(user_results)
            
            if search_scope in ["user_priority", "global"] and len(results) < limit:
                # 搜索全局图片
                remaining_limit = limit - len(results)
                global_results = await self._search_global_images(
                    query, user_id, remaining_limit, self.global_similarity_threshold, boost_factors
                )
                results.extend(global_results)
            
            # 按分数排序并限制数量
            results.sort(key=lambda x: x.score, reverse=True)
            final_results = results[:limit]
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "语义", query, user_id, len(final_results), duration_ms
            )
            
            return final_results
            
        except Exception as e:
            self.logger.error(
                "语义搜索失败",
                extra_data={
                    "query": query[:100],
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="semantic_search_error"
            )
            return []
    
    async def search_similar(
        self,
        reference_image_id: str,
        user_id: str,
        limit: int = 5,
        similarity_threshold: Optional[float] = None,
        **kwargs
    ) -> List[SearchResult]:
        """
        基于参考图片的语义搜索
        
        Args:
            reference_image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            similarity_threshold: 相似度阈值
            **kwargs: 其他参数
            
        Returns:
            语义相似图片搜索结果
        """
        start_time = time.time()
        
        try:
            self._validate_search_params(user_id=user_id, limit=limit)
            
            # 获取参考图片信息
            reference_image = await self.repository.get_image_by_id(reference_image_id)
            if not reference_image:
                return []
            
            # 检查用户权限
            if reference_image.user_id != user_id:
                return []
            
            if not reference_image.prompt:
                self.logger.warning(
                    "参考图片缺少提示词信息",
                    extra_data={"reference_image_id": reference_image_id}
                )
                return []
            
            # 使用参考图片的提示词进行语义搜索
            results = await self.search(
                query=reference_image.prompt,
                user_id=user_id,
                limit=limit + 1,  # +1 排除参考图片本身
                similarity_threshold=similarity_threshold,
                search_scope="user_priority"
            )
            
            # 排除参考图片本身，并更新匹配类型
            filtered_results = []
            for result in results:
                if result.image_id != reference_image_id:
                    result.match_type = "semantic_similar"
                    result.metadata.update({
                        "reference_image_id": reference_image_id,
                        "reference_prompt": reference_image.prompt[:100]
                    })
                    filtered_results.append(result)
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "语义相似", None, user_id, len(filtered_results), duration_ms
            )
            
            return filtered_results[:limit]
            
        except Exception as e:
            self.logger.error(
                "语义相似搜索失败",
                extra_data={
                    "reference_image_id": reference_image_id,
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="semantic_similar_search_error"
            )
            return []
    
    async def _search_user_images(
        self,
        query: str,
        user_id: str,
        limit: int,
        threshold: float,
        boost_factors: Optional[Dict[str, float]] = None
    ) -> List[SearchResult]:
        """搜索用户图片"""
        try:
            user_images, _ = await self.repository.get_user_images(user_id, 0, 1000)
            
            similar_images = []
            for image in user_images:
                if not image.prompt:
                    continue
                
                similarity = self._calculate_text_similarity(query, image.prompt)
                if similarity >= threshold:
                    # 计算提升后的分数
                    boosted_score = self._calculate_relevance_score(
                        similarity, boost_factors
                    )
                    
                    similar_images.append((image, boosted_score, similarity))
            
            # 按分数排序
            similar_images.sort(key=lambda x: x[1], reverse=True)
            
            results = []
            for image, score, raw_similarity in similar_images[:limit]:
                result = SearchResult(
                    image_id=image.id,
                    score=score * 100,  # 转换为百分比
                    match_type="semantic_user",
                    confidence=raw_similarity,
                    metadata={
                        "raw_similarity": raw_similarity,
                        "is_user_owned": True,
                        "prompt_preview": image.prompt[:100] if image.prompt else ""
                    }
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            self.logger.error(f"用户图片语义搜索失败: {e}")
            return []
    
    async def _search_global_images(
        self,
        query: str,
        user_id: str,
        limit: int,
        threshold: float,
        boost_factors: Optional[Dict[str, float]] = None
    ) -> List[SearchResult]:
        """搜索全局图片"""
        try:
            # 获取所有公开图片或其他用户图片（需要权限控制）
            all_images = await self.repository.get_all_images(0, 2000)
            
            similar_images = []
            for image in all_images:
                # 排除用户自己的图片
                if image.user_id == user_id:
                    continue
                
                if not image.prompt:
                    continue
                
                similarity = self._calculate_text_similarity(query, image.prompt)
                if similarity >= threshold:
                    # 全局搜索分数稍微降低
                    adjusted_score = similarity * 0.9
                    boosted_score = self._calculate_relevance_score(
                        adjusted_score, boost_factors
                    )
                    
                    similar_images.append((image, boosted_score, similarity))
            
            # 按分数排序
            similar_images.sort(key=lambda x: x[1], reverse=True)
            
            results = []
            for image, score, raw_similarity in similar_images[:limit]:
                result = SearchResult(
                    image_id=image.id,
                    score=score * 100,  # 转换为百分比
                    match_type="semantic_global",
                    confidence=raw_similarity,
                    metadata={
                        "raw_similarity": raw_similarity,
                        "is_user_owned": False,
                        "original_user_id": image.user_id,
                        "prompt_preview": image.prompt[:100] if image.prompt else ""
                    }
                )
                results.append(result)
            
            return results
            
        except Exception as e:
            self.logger.error(f"全局图片语义搜索失败: {e}")
            return []
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        计算文本相似度（改进的Jaccard相似度 + TF-IDF权重）
        
        Args:
            text1: 文本1
            text2: 文本2
            
        Returns:
            相似度分数 (0-1)
        """
        try:
            # 预处理文本
            words1 = self._preprocess_text(text1)
            words2 = self._preprocess_text(text2)
            
            if not words1 or not words2:
                return 0.0
            
            # 计算基础Jaccard相似度
            intersection = len(words1.intersection(words2))
            union = len(words1.union(words2))
            jaccard_similarity = intersection / union if union > 0 else 0.0
            
            # 计算词频权重相似度
            tf_similarity = self._calculate_tf_similarity(words1, words2)
            
            # 检查语义关键词匹配
            semantic_boost = self._calculate_semantic_boost(text1, text2)
            
            # 综合相似度
            final_similarity = (
                jaccard_similarity * 0.4 +
                tf_similarity * 0.4 +
                semantic_boost * 0.2
            )
            
            return min(final_similarity, 1.0)
            
        except Exception:
            return 0.0
    
    def _preprocess_text(self, text: str) -> Set[str]:
        """预处理文本"""
        # 转换为小写
        text = text.lower()
        
        # 移除标点符号，保留中英文字符和数字
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        
        # 分词（简单的空格分割）
        words = set(text.split())
        
        # 移除停用词和短词
        words = {word for word in words if len(word) > 1 and word not in self.stop_words}
        
        return words
    
    def _calculate_tf_similarity(self, words1: Set[str], words2: Set[str]) -> float:
        """计算词频权重相似度"""
        try:
            # 计算词频
            all_words = words1.union(words2)
            if not all_words:
                return 0.0
            
            # 简化的TF计算
            tf1 = {word: 1.0 / len(words1) for word in words1}
            tf2 = {word: 1.0 / len(words2) for word in words2}
            
            # 计算余弦相似度
            dot_product = sum(tf1.get(word, 0) * tf2.get(word, 0) for word in all_words)
            norm1 = sum(tf ** 2 for tf in tf1.values()) ** 0.5
            norm2 = sum(tf ** 2 for tf in tf2.values()) ** 0.5
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
            
        except Exception:
            return 0.0
    
    def _calculate_semantic_boost(self, text1: str, text2: str) -> float:
        """计算语义提升分数"""
        try:
            # 定义语义关键词组
            semantic_groups = {
                'animals': ['cat', 'dog', 'bird', 'fish', 'animal', '猫', '狗', '鸟', '鱼', '动物'],
                'nature': ['tree', 'flower', 'mountain', 'sea', 'nature', '树', '花', '山', '海', '自然'],
                'people': ['person', 'man', 'woman', 'child', 'people', '人', '男人', '女人', '孩子'],
                'art': ['painting', 'drawing', 'art', 'sketch', '画', '艺术', '素描'],
                'colors': ['red', 'blue', 'green', 'yellow', 'color', '红', '蓝', '绿', '黄', '颜色']
            }
            
            text1_lower = text1.lower()
            text2_lower = text2.lower()
            
            boost_score = 0.0
            
            for group, keywords in semantic_groups.items():
                # 检查两个文本是否都包含该组的关键词
                has_group1 = any(keyword in text1_lower for keyword in keywords)
                has_group2 = any(keyword in text2_lower for keyword in keywords)
                
                if has_group1 and has_group2:
                    boost_score += 0.2
            
            return min(boost_score, 1.0)
            
        except Exception:
            return 0.0
    
    async def get_semantic_search_statistics(self, user_id: str) -> Dict[str, Any]:
        """
        获取语义搜索统计信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            统计信息
        """
        try:
            # 获取用户图片中有提示词的数量
            user_images_with_prompt = await self.repository.count_user_images_with_prompt(user_id)
            
            # 获取用户图片总数
            total_user_images = await self.repository.count_user_images(user_id)
            
            # 计算可语义搜索的比例
            searchable_percentage = (
                (user_images_with_prompt / total_user_images * 100) 
                if total_user_images > 0 else 0
            )
            
            return {
                "total_user_images": total_user_images,
                "images_with_prompt": user_images_with_prompt,
                "semantic_searchable_percentage": round(searchable_percentage, 2),
                "can_semantic_search": user_images_with_prompt > 0,
                "similarity_thresholds": {
                    "user_threshold": self.user_similarity_threshold,
                    "global_threshold": self.global_similarity_threshold
                }
            }
            
        except Exception as e:
            self.logger.error(
                "获取语义搜索统计失败",
                extra_data={
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e
            )
            return {
                "total_user_images": 0,
                "images_with_prompt": 0,
                "semantic_searchable_percentage": 0,
                "can_semantic_search": False,
                "similarity_thresholds": {}
            }