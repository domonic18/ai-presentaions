"""
精确搜索服务
基于prompt_hash进行精确匹配搜索
"""

import hashlib
import time
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from .base_search import BaseSearchService, SearchResult


class ExactSearchService(BaseSearchService):
    """精确搜索服务"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.repository = ImageRepository(db)
    
    async def search(
        self,
        query: str,
        user_id: str,
        limit: int = 10,
        model_name: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        **kwargs
    ) -> List[SearchResult]:
        """
        基于prompt_hash的精确搜索
        
        Args:
            query: 搜索查询（提示词）
            user_id: 用户ID
            limit: 返回结果数量
            model_name: 模型名称
            width: 图片宽度
            height: 图片高度
            **kwargs: 其他参数
            
        Returns:
            精确匹配的搜索结果
        """
        start_time = time.time()
        
        try:
            self._validate_search_params(query, user_id, limit)
            
            # 生成提示词哈希
            prompt_hash = self._generate_prompt_hash(query, model_name, width, height)
            
            self.logger.info(
                "开始精确搜索",
                extra_data={
                    "prompt_hash": prompt_hash,
                    "query_preview": query[:100],
                    "user_id": user_id,
                    "model_name": model_name,
                    "dimensions": f"{width}x{height}" if width and height else None
                },
                operation="exact_search_start"
            )
            
            # 优先搜索用户自己的图片
            user_images = await self.repository.get_by_prompt_hash(prompt_hash, user_id, limit)
            results = []
            
            for image in user_images:
                result = SearchResult(
                    image_id=image.id,
                    score=100.0,  # 精确匹配分数最高
                    match_type="exact_match_user",
                    confidence=1.0,
                    metadata={
                        "prompt_hash": prompt_hash,
                        "is_user_owned": True
                    }
                )
                results.append(result)
            
            # 如果用户图片不足，搜索其他用户的公开图片
            if len(results) < limit:
                remaining_limit = limit - len(results)
                global_images = await self.repository.get_by_prompt_hash(
                    prompt_hash, None, remaining_limit
                )
                
                # 过滤掉已经包含的用户图片
                user_image_ids = {result.image_id for result in results}
                
                for image in global_images:
                    if image.id not in user_image_ids:
                        result = SearchResult(
                            image_id=image.id,
                            score=95.0,  # 全局精确匹配分数稍低
                            match_type="exact_match_global",
                            confidence=1.0,
                            metadata={
                                "prompt_hash": prompt_hash,
                                "is_user_owned": False,
                                "original_user_id": image.user_id
                            }
                        )
                        results.append(result)
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "精确", query, user_id, len(results), duration_ms
            )
            
            return results[:limit]
            
        except Exception as e:
            self.logger.error(
                "精确搜索失败",
                extra_data={
                    "query": query[:100],
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="exact_search_error"
            )
            return []
    
    async def search_similar(
        self,
        reference_image_id: str,
        user_id: str,
        limit: int = 5,
        **kwargs
    ) -> List[SearchResult]:
        """
        基于参考图片的精确匹配搜索
        
        Args:
            reference_image_id: 参考图片ID
            user_id: 用户ID
            limit: 返回结果数量
            **kwargs: 其他参数
            
        Returns:
            相似图片搜索结果
        """
        start_time = time.time()
        
        try:
            self._validate_search_params(user_id=user_id, limit=limit)
            
            # 获取参考图片信息
            reference_image = await self.repository.get_image_by_id(reference_image_id)
            if not reference_image:
                self.logger.warning(
                    "参考图片不存在",
                    extra_data={
                        "reference_image_id": reference_image_id,
                        "user_id": user_id
                    }
                )
                return []
            
            # 检查用户权限
            if reference_image.user_id != user_id:
                self.logger.warning(
                    "用户无权访问参考图片",
                    extra_data={
                        "reference_image_id": reference_image_id,
                        "user_id": user_id,
                        "image_owner": reference_image.user_id
                    }
                )
                return []
            
            # 使用参考图片的prompt_hash进行搜索
            if not reference_image.prompt_hash:
                self.logger.warning(
                    "参考图片缺少prompt_hash",
                    extra_data={
                        "reference_image_id": reference_image_id
                    }
                )
                return []
            
            # 搜索相同prompt_hash的图片
            similar_images = await self.repository.get_by_prompt_hash(
                reference_image.prompt_hash, user_id, limit + 1  # +1 排除参考图片本身
            )
            
            results = []
            for image in similar_images:
                if image.id != reference_image_id:  # 排除参考图片本身
                    result = SearchResult(
                        image_id=image.id,
                        score=100.0,
                        match_type="exact_similar",
                        confidence=1.0,
                        metadata={
                            "reference_image_id": reference_image_id,
                            "prompt_hash": reference_image.prompt_hash
                        }
                    )
                    results.append(result)
            
            duration_ms = (time.time() - start_time) * 1000
            
            await self._log_search_activity(
                "精确相似", None, user_id, len(results), duration_ms
            )
            
            return results[:limit]
            
        except Exception as e:
            self.logger.error(
                "精确相似搜索失败",
                extra_data={
                    "reference_image_id": reference_image_id,
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e,
                operation="exact_similar_search_error"
            )
            return []
    
    def _generate_prompt_hash(
        self,
        prompt: str,
        model_name: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None
    ) -> str:
        """
        生成提示词哈希值
        
        Args:
            prompt: 提示词
            model_name: 模型名称
            width: 图片宽度
            height: 图片高度
            
        Returns:
            SHA256哈希值
        """
        hash_input = prompt.strip()
        
        if model_name:
            hash_input += f"|{model_name}"
        
        if width and height:
            hash_input += f"|{width}x{height}"
        
        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
    
    async def get_exact_match_statistics(self, user_id: str) -> Dict[str, Any]:
        """
        获取精确匹配统计信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            统计信息
        """
        try:
            # 获取用户图片中有prompt_hash的数量
            user_images_with_hash = await self.repository.count_user_images_with_prompt_hash(user_id)
            
            # 获取用户图片总数
            total_user_images = await self.repository.count_user_images(user_id)
            
            # 计算可精确搜索的比例
            searchable_percentage = (
                (user_images_with_hash / total_user_images * 100) 
                if total_user_images > 0 else 0
            )
            
            return {
                "total_user_images": total_user_images,
                "images_with_prompt_hash": user_images_with_hash,
                "exact_searchable_percentage": round(searchable_percentage, 2),
                "can_exact_search": user_images_with_hash > 0
            }
            
        except Exception as e:
            self.logger.error(
                "获取精确匹配统计失败",
                extra_data={
                    "user_id": user_id,
                    "error": str(e)
                },
                exception=e
            )
            return {
                "total_user_images": 0,
                "images_with_prompt_hash": 0,
                "exact_searchable_percentage": 0,
                "can_exact_search": False
            }