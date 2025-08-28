"""
生成图片业务逻辑层
重构后的简洁版本，专注于核心业务逻辑，集成COS存储和智能检索
"""

import asyncio
import hashlib
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import GeneratedImage
from app.repositories.image import GeneratedImageRepository
from app.schemas.image_generation import (
    GeneratedImageCreate, 
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest,
    ImageGenerationResponse,
    ImageGenerationImageInfo
)
from app.services.generation.image_generator import ImageGenerator
from app.services.image.intelligent_search import IntelligentImageSearchService
from app.services.image.storage.cos_storage import COSStorage
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeneratedImageService:
    """生成图片服务 - 重构版本，集成COS存储和智能检索"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = GeneratedImageRepository(db)
        self.image_generator = ImageGenerator()
        self.intelligent_search = IntelligentImageSearchService(db)
        self.cos_storage = COSStorage()
    
    async def create_generated_image(
        self, 
        create_data: GeneratedImageCreate, 
        user_id: str
    ) -> GeneratedImageResponse:
        """创建生成图片记录"""
        try:
            image = await self.repository.create_generated_image(create_data, user_id)
            return GeneratedImageResponse.model_validate(image)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建图片记录失败: {str(e)}"
            ) from e
    
    async def get_generated_image_by_id(
        self, 
        image_id: str, 
        user_id: str
    ) -> Optional[GeneratedImageResponse]:
        """获取生成图片"""
        image = await self.repository.get_generated_image_by_id(image_id)
        if not image:
            return None
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此图片"
            )
        
        return GeneratedImageResponse.model_validate(image)
    
    async def list_generated_images(
        self, 
        user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> GeneratedImageListResponse:
        """获取用户的生成图片列表"""
        try:
            images, total = await self.repository.get_user_generated_images(
                user_id, skip, limit
            )
            
            # 转换响应格式以匹配前端期望
            image_responses = []
            for image in images:
                image_data = GeneratedImageResponse.model_validate(image).model_dump()
                # 添加前端需要的字段
                image_data["url"] = image_data.get("image_url", "")
                image_data["storage_type"] = "cos" if image_data.get("cos_key") else "local"
                image_data["is_cos_stored"] = bool(image_data.get("cos_key"))
                image_responses.append(image_data)
                
                logger.debug(
                    "转换图片响应格式",
                    extra_data={
                        "image_id": image_data.get("id"),
                        "original_image_url": image_data.get("image_url"),
                        "computed_url": image_data.get("url"),
                        "cos_key": image_data.get("cos_key"),
                        "storage_type": image_data.get("storage_type"),
                        "is_cos_stored": image_data.get("is_cos_stored")
                    },
                    user_id=user_id,
                    operation="transform_image_response"
                )
            
            return GeneratedImageListResponse(
                items=image_responses,
                total=total,
                skip=skip,
                limit=limit
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取图片列表失败: {str(e)}"
            ) from e
    
    async def delete_generated_image(
        self, 
        image_id: str, 
        user_id: str
    ) -> bool:
        """删除生成图片"""
        # 先检查图片是否存在且属于用户
        image = await self.repository.get_generated_image_by_id(image_id)
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片不存在"
            )
        
        if image.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此图片"
            )
        
        try:
            # 如果图片存储在COS，先删除COS对象
            if image.cos_key:
                await self.cos_storage.delete_image(image.cos_key)
                logger.info(
                    message="删除COS图片对象",
                    extra_data={"cos_key": image.cos_key},
                    user_id=user_id,
                    operation="delete_cos_image"
                )
            
            return await self.repository.delete_generated_image(image_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除图片失败: {str(e)}"
            ) from e
    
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
                    "model": request.model_name
                },
                user_id=user_id,
                operation="generate_image_start"
            )
            
            # 第一步：智能检索已存在的图片
            existing_images = await self.intelligent_search.search_existing_images(
                prompt=request.prompt,
                model_name=request.model_name,
                user_id=user_id,
                width=request.width,
                height=request.height,
                limit=3
            )
            
            if existing_images:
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
                
                # 为复用的图片生成新的预签名URL
                access_url = best_match.get('url', '')
                if best_match.get('cos_key'):
                    access_url = self.cos_storage.generate_presigned_url(best_match['cos_key'])
                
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
            
            # 第二步：没有找到匹配的图片，调用AI生成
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
                upload_result = await self.cos_storage.upload_image(
                    image_data=image_data,
                    user_id=user_id,
                    prompt=request.prompt,
                    model_name=request.model_name
                )
                
                if not upload_result.get('success'):
                    logger.warning(
                        message="COS上传失败，降级到本地存储",
                        extra_data={
                            "error": upload_result.get('error'),
                            "cos_key": cos_key
                        },
                        user_id=user_id,
                        operation="generate_new_image_cos_fallback"
                    )
                    # 降级到本地存储
                    cos_key = None
                    cos_bucket = None
                    cos_region = None
                else:
                    cos_key = upload_result['cos_key']
                    cos_bucket = upload_result['cos_bucket']
                    cos_region = upload_result['cos_region']
                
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
                create_data = GeneratedImageCreate(
                    prompt=request.prompt,
                    image_url=image_url,
                    model_name=request.model_name,
                    width=request.width,
                    height=request.height,
                    cos_key=cos_key,
                    cos_bucket=cos_bucket,
                    cos_region=cos_region
                )
                
                saved_image = await self.create_generated_image(create_data, user_id)
                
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
            access_url = self.cos_storage.generate_presigned_url(cos_key)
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
    
    async def search_images(
        self,
        prompt: str,
        user_id: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """搜索图片"""
        try:
            results = await self.intelligent_search.search_existing_images(
                prompt=prompt,
                model_name="",  # 不限制模型
                user_id=user_id,
                limit=limit
            )
            
            return {
                "success": True,
                "results": results,
                "total": len(results)
            }
            
        except Exception as e:
            logger.error(f"搜索图片失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "results": [],
                "total": 0
            }
    
    async def get_image_statistics(self, user_id: str) -> Dict[str, Any]:
        """获取图片统计信息"""
        try:
            stats = await self.intelligent_search.get_search_statistics(user_id)
            return {
                "success": True,
                "statistics": stats
            }
        except Exception as e:
            logger.error(f"获取图片统计信息失败: {e}")
            return {
                "success": False,
                "error": str(e),
                "statistics": {}
            } 