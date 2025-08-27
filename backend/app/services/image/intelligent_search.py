"""
智能图片检索服务
实现基于prompt_hash的精确匹配和COS MetaInsight的语义搜索
"""

import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import GeneratedImageRepository
from app.services.image.cos_storage import COSStorageService
from app.core.logging import get_logger

logger = get_logger(__name__)


class IntelligentImageSearchService:
    """智能图片检索服务"""
    
    def __init__(self, db: AsyncSession, cos_service: Optional[COSStorageService] = None):
        self.db = db
        self.repository = GeneratedImageRepository(db)
        self.cos_service = cos_service or COSStorageService()
    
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
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        搜索已存在的图片，优先使用精确匹配
        
        Args:
            prompt: 图片生成提示词
            model_name: 模型名称
            user_id: 用户ID
            width: 图片宽度
            height: 图片高度
            limit: 返回结果数量限制
            
        Returns:
            匹配的图片列表
        """
        try:
            # 生成提示词哈希
            prompt_hash = self._generate_prompt_hash(prompt, model_name, width, height)
            
            logger.info(
                message="开始智能检索图片",
                extra_data={
                    "prompt_hash": prompt_hash,
                    "prompt_preview": prompt[:100],
                    "model_name": model_name,
                    "user_id": user_id
                },
                operation="intelligent_search_start"
            )
            
            # 1. 精确匹配：基于prompt_hash查找完全相同的图片
            exact_matches = await self._search_exact_matches(prompt_hash, user_id, limit)
            
            if exact_matches:
                logger.info(
                    message="找到精确匹配的图片",
                    extra_data={
                        "count": len(exact_matches),
                        "prompt_hash": prompt_hash
                    },
                    operation="intelligent_search_exact_match"
                )
                return exact_matches
            
            # 2. 用户内相似搜索：查找用户历史图片中的相似提示词
            user_similar = await self._search_user_similar_images(prompt, user_id, limit)
            
            if user_similar:
                logger.info(
                    message="找到用户内相似图片",
                    extra_data={
                        "count": len(user_similar),
                        "user_id": user_id
                    },
                    operation="intelligent_search_user_similar"
                )
                return user_similar
            
            # 3. 全局相似搜索：查找所有用户中的相似图片（可选，需要权限控制）
            global_similar = await self._search_global_similar_images(prompt, limit)
            
            if global_similar:
                logger.info(
                    message="找到全局相似图片",
                    extra_data={
                        "count": len(global_similar)
                    },
                    operation="intelligent_search_global_similar"
                )
                return global_similar
            
            logger.info(
                message="未找到匹配的图片",
                extra_data={
                    "prompt_hash": prompt_hash,
                    "user_id": user_id
                },
                operation="intelligent_search_no_match"
            )
            return []
            
        except Exception as e:
            logger.error(
                message="智能检索失败",
                extra_data={
                    "error": str(e),
                    "prompt": prompt[:100],
                    "user_id": user_id
                },
                operation="intelligent_search_error"
            )
            return []
    
    async def _search_exact_matches(
        self, 
        prompt_hash: str, 
        user_id: str, 
        limit: int
    ) -> List[Dict[str, Any]]:
        """搜索精确匹配的图片"""
        try:
            # 优先查找用户自己的图片
            user_images = await self.repository.get_by_prompt_hash(prompt_hash, user_id, limit)
            
            if user_images:
                return await self._format_search_results(user_images, "exact_match_user")
            
            # 如果用户没有，查找其他用户的图片（需要权限控制）
            # 这里可以根据业务需求决定是否允许跨用户访问
            all_images = await self.repository.get_by_prompt_hash(prompt_hash, None, limit)
            
            if all_images:
                return await self._format_search_results(all_images, "exact_match_global")
            
            return []
            
        except Exception as e:
            logger.error(f"精确匹配搜索失败: {e}")
            return []
    
    async def _search_user_similar_images(
        self, 
        prompt: str, 
        user_id: str, 
        limit: int
    ) -> List[Dict[str, Any]]:
        """搜索用户内相似图片"""
        try:
            # 使用简单的文本相似度搜索
            # 这里可以实现更复杂的语义搜索算法
            user_images, _ = await self.repository.get_user_generated_images(user_id, 0, 100)
            
            similar_images = []
            for image in user_images:
                similarity = self._calculate_text_similarity(prompt, image.prompt)
                if similarity > 0.6:  # 降低相似度阈值，使其更容易匹配
                    similar_images.append((image, similarity))
            
            # 按相似度排序
            similar_images.sort(key=lambda x: x[1], reverse=True)
            
            # 取前limit个
            top_images = [img for img, _ in similar_images[:limit]]
            
            if top_images:
                return await self._format_search_results(top_images, "user_similar")
            
            return []
            
        except Exception as e:
            logger.error(f"用户相似图片搜索失败: {e}")
            return []
    
    async def _search_global_similar_images(
        self, 
        prompt: str, 
        limit: int
    ) -> List[Dict[str, Any]]:
        """搜索全局相似图片"""
        try:
            # 这里可以实现基于COS MetaInsight的语义搜索
            # 暂时使用简单的文本相似度搜索
            # TODO: 集成腾讯云COS MetaInsight服务
            
            # 获取所有图片（需要分页处理）
            all_images = await self.repository.get_all_generated_images(0, 1000)
            
            similar_images = []
            for image in all_images:
                similarity = self._calculate_text_similarity(prompt, image.prompt)
                if similarity > 0.8:  # 全局搜索使用更高的相似度阈值
                    similar_images.append((image, similarity))
            
            # 按相似度排序
            similar_images.sort(key=lambda x: x[1], reverse=True)
            
            # 取前limit个
            top_images = [img for img, _ in similar_images[:limit]]
            
            if top_images:
                return await self._format_search_results(top_images, "global_similar")
            
            return []
            
        except Exception as e:
            logger.error(f"全局相似图片搜索失败: {e}")
            return []
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度（简单的Jaccard相似度）"""
        try:
            # 转换为小写并分词
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            
            if not words1 or not words2:
                return 0.0
            
            # 计算Jaccard相似度
            intersection = len(words1.intersection(words2))
            union = len(words1.union(words2))
            
            return intersection / union if union > 0 else 0.0
            
        except Exception:
            return 0.0
    
    async def _format_search_results(
        self, 
        images: List, 
        match_type: str
    ) -> List[Dict[str, Any]]:
        """格式化搜索结果"""
        results = []
        
        for image in images:
            try:
                # 生成COS访问URL
                cos_url = self.cos_service.generate_presigned_url(image.cos_key) if image.cos_key else None
                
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
                    "match_type": match_type,
                    "confidence": 1.0 if match_type == "exact_match_user" else 0.8
                }
                
                results.append(result)
                
            except Exception as e:
                logger.warning(f"格式化图片结果失败: {e}")
                continue
        
        return results
    
    async def get_search_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取搜索统计信息"""
        try:
            # 获取用户图片总数
            total_images = await self.repository.count_user_images(user_id)
            
            # 获取COS存储的图片数量
            cos_images = await self.repository.count_cos_stored_images(user_id)
            
            # 获取本地存储的图片数量
            local_images = await self.repository.count_local_stored_images(user_id)
            
            return {
                "total_images": total_images,
                "cos_stored": cos_images,
                "local_stored": local_images,
                "cos_usage_percentage": (cos_images / total_images * 100) if total_images > 0 else 0
            }
            
        except Exception as e:
            logger.error(f"获取搜索统计信息失败: {e}")
            return {
                "total_images": 0,
                "cos_stored": 0,
                "local_stored": 0,
                "cos_usage_percentage": 0
            }
