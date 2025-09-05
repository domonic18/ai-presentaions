"""
图片生成服务 - 负责幻灯片图片的生成和管理
"""

from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.image_generation import ImageGenerationRequest
from app.services.image.generation_handler import ImageGenerationHandler

logger = get_logger(__name__)


class ImageGenerationError(Exception):
    """图片生成错误"""
    pass


class ImageGenerationService:
    """图片生成服务 - 负责幻灯片图片的生成和管理"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def generate_slide_image(
        self, 
        prompt: str, 
        theme: str, 
        image_model_name: Optional[str] = None, 
        user_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """生成单张幻灯片图片"""
        
        try:
            # 验证图片模型名称
            if not image_model_name:
                logger.warning(
                    message="未指定图片生成模型",
                    operation="no_image_model_specified"
                )
                return None
            
            # 创建图片生成请求
            image_request = ImageGenerationRequest(
                prompt=prompt,
                model_name=image_model_name,
                search_enabled=True,
                style=f"{theme} presentation style"
            )
            
            # 使用图片生成处理器
            handler = ImageGenerationHandler(self.db)
            response = await handler.handle_generate_image(
                image_request, 
                user_id
            )
            
            # 检查响应并返回图片元信息
            if response.success and response.image:
                return self._format_image_response(response.image)
            else:
                self._log_image_generation_failure(prompt, response.error)
                return None
            
        except Exception as e:
            self._log_image_generation_error(prompt, str(e))
            return None
    
    def _format_image_response(self, image) -> Dict[str, Any]:
        """格式化图片响应"""
        return {
            "cos_key": image.cos_key,
            "model_name": image.model_name,
            "width": image.width,
            "height": image.height,
            "storage_type": image.storage_type,
            "is_cos_stored": image.is_cos_stored
        }
    
    def _log_image_generation_failure(self, prompt: str, error: Optional[str]):
        """记录图片生成失败日志"""
        logger.warning(
            message="图片生成失败",
            extra_data={
                "prompt": prompt[:100],  # 截断长提示词
                "error": error or "未知错误"
            },
            operation="image_generation_failed"
        )
    
    def _log_image_generation_error(self, prompt: str, error: str):
        """记录图片生成错误日志"""
        logger.warning(
            message="图片生成失败",
            extra_data={
                "prompt": prompt[:100],  # 截断长提示词
                "error": error
            },
            operation="image_generation_error"
        )