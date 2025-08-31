"""
图片生成服务 - 专注于AI图片生成业务逻辑
"""

import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.schemas.image_generation import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    ImageGenerationImageInfo
)
from app.services.generation.image_generator import ImageGenerator
from app.services.image.search.providers import MetaInsightProvider
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageGenerationService:
    """图片生成服务 - 专注于AI图片生成业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.image_generator = ImageGenerator()
        self.search_provider = MetaInsightProvider(db)
        self.cos_storage = COSStorage()
    
    
    async def generate_image(
        self, 
        request: ImageGenerationRequest, 
        user_id: str
    ) -> ImageGenerationResponse:
        """生成图片 - 集成智能检索和COS存储"""
        try:
            logger.info(
                message="开始生成图片",
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name,
                    "search_enabled": request.search_enabled
                },
                user_id=user_id,
                operation="generate_image_start"
            )
            
            # 第一步：根据配置决定是否进行智能检索
            existing_images = []
            if request.search_enabled:
                logger.info(
                    message="启用智能搜索，开始检索已存在的图片",
                    extra_data={
                        "match_threshold": request.match_threshold,
                        "confidence_threshold": request.confidence_threshold,
                        "search_limit": request.search_limit
                    },
                    user_id=user_id,
                    operation="generate_image_search_start"
                )
                
                search_results = await self.search_provider.search(
                    query=request.prompt,
                    user_id=user_id,
                    limit=request.search_limit or 3,
                    confidence_threshold=(request.confidence_threshold or 50) / 100.0
                )
            else:
                logger.info(
                    message="智能搜索已禁用，直接跳过搜索步骤",
                    user_id=user_id,
                    operation="generate_image_search_skipped"
                )
                search_results = []
            
            # 转换搜索结果格式
            for result in search_results:
                image = await self.repository.get_image_by_id(result.image_id)
                if image:
                    existing_images.append({
                        "id": image.id,
                        "prompt": image.prompt,
                        "model_name": image.model_name,
                        "width": image.width,
                        "height": image.height,
                        "cos_key": image.cos_key,
                        "image_url": image.image_url,
                        "score": result.score,
                        "match_type": result.match_type,
                        "confidence": result.confidence
                    })
            
            if existing_images and request.search_enabled:
                # 找到匹配的图片，直接返回
                best_match = existing_images[0]
                logger.info(
                    message="找到匹配的已存在图片，无需重新生成",
                    extra_data={
                        "image_id": best_match["id"],
                        "match_type": best_match["match_type"],
                        "confidence": best_match["confidence"]
                    },
                    user_id=user_id,
                    operation="generate_image_reuse_existing"
                )
                
                # 为复用的图片生成访问URL
                access_url = best_match.get('image_url', '')
                if best_match.get('cos_key'):
                    # 如果有COS key，生成预签名URL
                    access_url = await self.cos_storage.generate_url(best_match['cos_key'])
                elif not access_url and best_match.get('image_url'):
                    # 使用原始image_url作为fallback
                    access_url = best_match['image_url']
                
                image_info = ImageGenerationImageInfo(
                    id=best_match["id"],
                    url=access_url,
                    cos_key=best_match.get("cos_key"),
                    prompt=request.prompt,
                    model_name=request.model_name,
                    width=best_match.get("width"),
                    height=best_match.get("height"),
                    storage_type="cos" if best_match.get("cos_key") else "local",
                    is_cos_stored=bool(best_match.get("cos_key")),
                    expires_at=datetime.now().replace(microsecond=0) + timedelta(hours=1) if best_match.get("cos_key") else None
                )
                
                return ImageGenerationResponse(
                    success=True,
                    reused=True,
                    image=image_info,
                    message=f"找到匹配的图片，匹配类型: {best_match['match_type']}"
                )
            
            # 第二步：没有找到匹配的图片或搜索被禁用，调用AI生成
            logger.info(
                message="未找到匹配图片或搜索被禁用，开始AI生成新图片",
                extra_data={
                    "search_enabled": request.search_enabled,
                    "found_images": len(existing_images)
                },
                user_id=user_id,
                operation="generate_image_fallback_to_ai"
            )
            return await self._generate_new_image(request, user_id, with_cos=True)
                
        except HTTPException:
            raise
        except ValueError as e:
            if "API key is required" in str(e):
                logger.error(
                    message="图片生成失败 - API密钥未配置",
                    extra_data={
                        "error": str(e),
                        "model": request.model_name,
                        "user_id": user_id
                    },
                    user_id=user_id,
                    operation="generate_image_api_key_missing"
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"图片生成失败: 模型 '{request.model_name}' 的API密钥未配置，请通过管理界面配置API密钥"
                ) from e
            else:
                logger.error(
                    message="图片生成流程失败",
                    extra_data={"error": str(e)},
                    user_id=user_id,
                    operation="generate_image_flow_error"
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"图片生成失败: {str(e)}"
                ) from e
        except Exception as e:
            logger.error(
                message="图片生成流程失败",
                extra_data={"error": str(e)},
                user_id=user_id,
                operation="generate_image_flow_error"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"图片生成失败: {str(e)}"
            ) from e
    
    async def generate_image_direct(
        self, 
        request: ImageGenerationRequest, 
        user_id: str
    ) -> ImageGenerationResponse:
        """直接生成图片 - 不进行COS智能检索，仅调用模型生成"""
        try:
            logger.info(
                message="开始直接生成图片",
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
                },
                user_id=user_id,
                operation="generate_image_direct_start"
            )
            
            # 直接调用AI生成，不进行COS智能检索
            return await self._generate_new_image(request, user_id, with_cos=False)
                
        except HTTPException:
            raise
        except ValueError as e:
            if "API key is required" in str(e):
                logger.error(
                    message="直接图片生成失败 - API密钥未配置",
                    extra_data={
                        "error": str(e),
                        "model": request.model_name,
                        "user_id": user_id
                    },
                    user_id=user_id,
                    operation="generate_image_direct_api_key_missing"
                )
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"直接图片生成失败: 模型 '{request.model_name}' 的API密钥未配置，请通过管理界面配置API密钥"
                ) from e
            else:
                logger.error(
                    message="直接图片生成流程失败",
                    extra_data={"error": str(e)},
                    user_id=user_id,
                    operation="generate_image_direct_flow_error"
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"直接图片生成失败: {str(e)}"
                ) from e
        except Exception as e:
            logger.error(
                message="直接图片生成流程失败",
                extra_data={"error": str(e)},
                user_id=user_id,
                operation="generate_image_direct_flow_error"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"直接图片生成失败: {str(e)}"
            ) from e
    
    async def _generate_new_image(
        self, 
        request: ImageGenerationRequest, 
        user_id: str,
        with_cos: bool = True
    ) -> ImageGenerationResponse:
        """生成新图片的通用方法"""
        logger.info(
            message="未找到匹配图片，开始AI生成",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "with_cos": with_cos
            },
            user_id=user_id,
            operation="generate_new_image_ai_start"
        )
        
        image_url = await self.image_generator.generate_image(
            image_prompt=request.prompt,
            model_name=request.model_name,
            **request.model_dump(exclude={"prompt", "model_name"})
        )
        
        if not image_url:
            logger.error(
                message="图片生成失败，未获得有效的图片URL",
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
                },
                user_id=user_id,
                operation="generate_new_image_no_url"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="图片生成失败，未获得有效的图片URL"
            )
        
        # COS存储变量
        cos_key = None
        cos_bucket = None
        cos_region = None
        
        if with_cos:
            # 第三步：将生成的图片上传到COS
            try:
                # 下载图片数据
                image_data = await self._download_image_data(image_url)
                
                # 生成COS存储路径
                from app.core.cos import get_storage_path, get_cos_config
                cos_config = get_cos_config()
                cos_key = get_storage_path(
                    cos_config,
                    user_id=user_id,
                    date_str=datetime.now().strftime("%Y%m%d"),
                    filename=f"{hashlib.sha256(request.prompt.encode()).hexdigest()[:16]}.jpg"
                )
                
                # 上传到COS
                try:
                    upload_result = await self.cos_storage.upload(
                        data=image_data,
                        key=cos_key,
                        mime_type="image/jpeg",
                        metadata={
                            "user_id": user_id,
                            "prompt": request.prompt,
                            "model_name": request.model_name,
                            "generation_type": "ai_generated"
                        }
                    )
                    
                    # 设置COS信息
                    cos_key = upload_result.key
                    cos_bucket = upload_result.bucket
                    cos_region = upload_result.region
                    
                except Exception as e:
                    logger.warning(
                        message="COS上传失败，降级到本地存储",
                        extra_data={
                            "error": str(e),
                            "cos_key": cos_key
                        },
                        user_id=user_id,
                        operation="generate_new_image_cos_fallback"
                    )
                    # 降级到本地存储
                    cos_key = None
                    cos_bucket = None
                    cos_region = None
                
            except Exception as cos_error:
                logger.warning(
                    message="COS存储失败，降级到本地存储",
                    extra_data={"error": str(cos_error)},
                    user_id=user_id,
                    operation="generate_new_image_cos_fallback"
                )
                cos_key = None
                cos_bucket = None
                cos_region = None
        
        # 第四步：创建数据库记录（如果启用COS存储）
        saved_image = None
        if with_cos:
            try:
                from app.schemas.image import ImageCreate
                create_data = ImageCreate(
                    prompt=request.prompt,
                    image_url=image_url,
                    model_name=request.model_name,
                    width=request.width,
                    height=request.height,
                    file_size=len(image_data) if 'image_data' in locals() else 0,
                    mime_type="image/jpeg",
                    cos_key=cos_key,
                    cos_bucket=cos_bucket,
                    cos_region=cos_region,
                    source_type="generated"
                )
                
                saved_image = await self.repository.create_image(create_data, user_id)
                
            except Exception as db_error:
                logger.error(
                    message="保存图片记录失败",
                    extra_data={"error": str(db_error)},
                    user_id=user_id,
                    operation="generate_new_image_db_error"
                )
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"保存图片记录失败: {str(db_error)}"
                ) from db_error
        
        # 生成访问URL
        if cos_key:
            access_url = await self.cos_storage.generate_url(cos_key)
            expires_at = datetime.now().replace(microsecond=0) + timedelta(hours=1)
        else:
            access_url = image_url  # 使用原始URL
            expires_at = None
        
        # 创建图片信息对象
        from app.utils.cuid import generate_cuid
        image_info = ImageGenerationImageInfo(
            id=saved_image.id if saved_image else generate_cuid(),
            url=access_url,
            cos_key=cos_key,
            prompt=request.prompt,
            model_name=request.model_name,
            width=request.width,
            height=request.height,
            storage_type="cos" if cos_key else "direct",
            is_cos_stored=bool(cos_key),
            expires_at=expires_at
        )
        
        # 返回结果
        result = ImageGenerationResponse(
            success=True,
            reused=False,
            image=image_info,
            message="图片生成成功" if with_cos else "图片直接生成成功"
        )
        
        logger.info(
            message="图片生成成功",
            extra_data={
                "image_id": saved_image.id if saved_image else "not_saved",
                "cos_key": cos_key,
                "storage_type": "cos" if cos_key else "direct",
                "with_cos": with_cos
            },
            user_id=user_id,
            operation="generate_new_image_success"
        )
        
        return result
    
    async def _download_image_data(self, image_url: str) -> bytes:
        """下载图片数据"""
        try:
            import aiohttp
            
            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as response:
                    if response.status == 200:
                        return await response.read()
                    else:
                        raise Exception(f"下载图片失败，状态码: {response.status}")
                        
        except Exception as e:
            logger.error(f"下载图片数据失败: {e}")
            raise
    
 