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
from app.services.image.base_service import BaseImageService


class ImageGenerationService(BaseImageService):
    """图片生成服务 - 专注于AI图片生成业务逻辑"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.image_generator = ImageGenerator()
        self.search_provider = MetaInsightProvider(db)
    
    async def execute_core_operation(self, *args, **kwargs) -> Dict[str, Any]:
        """执行核心业务操作 - 图片生成的默认实现"""
        # 默认实现调用generate_image方法
        request = kwargs.get('request')
        user_id = kwargs.get('user_id', '')
        
        if request:
            return await self.generate_image(request, user_id)
        else:
            raise ValueError("缺少必要的参数: request")
    
    
    async def generate_image(
        self, 
        request: ImageGenerationRequest, 
        user_id: str
    ) -> ImageGenerationResponse:
        """生成图片 - 集成智能检索和COS存储"""
        try:
            # 第一步：根据配置决定是否进行智能检索
            existing_images = []
            if request.search_enabled:
                search_results = await self.search_provider.search(
                    query=request.prompt,
                    user_id=user_id,
                    limit=request.search_limit or 3,
                    confidence_threshold=(request.confidence_threshold or 50) / 100.0
                )
            else:
                search_results = []
            
            # 转换搜索结果格式
            for result in search_results:
                image = await self._get_image_by_id(result.image_id)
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
                
                # 为复用的图片生成访问URL
                access_url = best_match.get('image_url', '')
                if best_match.get('cos_key'):
                    # 如果有COS key，生成预签名URL
                    access_url = await self._generate_cos_url(best_match['cos_key'])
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
            return await self._generate_new_image(request, user_id, with_cos=True)
                
        except HTTPException:
            raise
        except ValueError as e:
            if "API key is required" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"图片生成失败: 模型 '{request.model_name}' 的API密钥未配置，请通过管理界面配置API密钥"
                ) from e
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"图片生成失败: {str(e)}"
                ) from e
        except Exception as e:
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
            # 直接调用AI生成，不进行COS智能检索
            return await self._generate_new_image(request, user_id, with_cos=False)
                
        except HTTPException:
            raise
        except ValueError as e:
            if "API key is required" in str(e):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"直接图片生成失败: 模型 '{request.model_name}' 的API密钥未配置，请通过管理界面配置API密钥"
                ) from e
            else:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"直接图片生成失败: {str(e)}"
                ) from e
        except Exception as e:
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
        
        image_url = await self.image_generator.generate_image(
            image_prompt=request.prompt,
            model_name=request.model_name,
            **request.model_dump(exclude={"prompt", "model_name"})
        )
        
        if not image_url:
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
                    
                except Exception:
                    # 降级到本地存储
                    cos_key = None
                    cos_bucket = None
                    cos_region = None
                
            except Exception:
                # 降级到本地存储
                cos_key = None
                cos_bucket = None
                cos_region = None
        
        # 第四步：创建数据库记录（如果启用COS存储）
        saved_image = None
        if with_cos:
            try:
                from app.schemas.image import ImageCreate
                # 获取文件大小，如果image_data存在则使用，否则为0
                file_size = 0
                if 'image_data' in locals():
                    file_size = len(image_data)
                elif image_url.startswith("data:image/") and ";base64," in image_url:
                    # 对于base64数据，计算解码后的大小
                    base64_data = image_url.split(";base64,")[1]
                    file_size = len(base64_data) * 3 // 4  # base64解码后的大致大小
                
                create_data = ImageCreate(
                    prompt=request.prompt,
                    image_url=image_url,
                    model_name=request.model_name,
                    width=request.width,
                    height=request.height,
                    file_size=file_size,
                    mime_type="image/jpeg",
                    cos_key=cos_key,
                    cos_bucket=cos_bucket,
                    cos_region=cos_region,
                    source_type="generated"
                )
                
                saved_image = await self.repository.create_image(create_data, user_id)
                
            except Exception as db_error:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"保存图片记录失败: {str(db_error)}"
                ) from db_error
        
        # 生成访问URL
        if cos_key:
            access_url = await self._generate_cos_url(cos_key)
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
        
        return result
    
    async def _download_image_data(self, image_url: str) -> bytes:
        """下载图片数据 - 支持HTTP URL和base64数据URI"""
        try:
            # 检查是否是base64数据URI
            if image_url.startswith("data:image/"):
                # 处理base64编码的图片数据
                import base64
                # 提取base64部分 (data:image/png;base64,<data>)
                if ";base64," in image_url:
                    base64_data = image_url.split(";base64,")[1]
                    # 解码base64数据
                    return base64.b64decode(base64_data)
                else:
                    raise ValueError("不支持的base64数据格式")
            else:
                # 处理HTTP URL
                import aiohttp
                
                async with aiohttp.ClientSession() as session:
                    async with session.get(image_url) as response:
                        if response.status == 200:
                            return await response.read()
                        else:
                            raise Exception(f"下载图片失败，状态码: {response.status}")
                            
        except Exception:
            raise
    
 