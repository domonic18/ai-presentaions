"""
演示文稿AI服务
重构后的清晰简洁版本
"""

import asyncio
from typing import Dict, Any, List, Optional, AsyncGenerator

from app.core.logging import get_logger
from app.schemas.presentation import GenerationRequest
from .base import ContentChunk, StatusUpdate, BaseAIClient
from .generators import OutlineGenerator, SlideGenerator, ImageGenerator, TitleGenerator

logger = get_logger(__name__)


class PresentationAIService(BaseAIClient):
    """演示文稿AI服务 - 重构后的简洁版本"""
    
    def __init__(self):
        super().__init__()
        
        # 确保MLflow状态干净
        if self.mlflow_tracker:
            self.mlflow_tracker._ensure_clean_state()
            
        self.outline_generator = OutlineGenerator()
        self.slide_generator = SlideGenerator()
        self.image_generator = ImageGenerator()
        self.title_generator = TitleGenerator()

    async def generate_content_stream(
        self,
        request: GenerationRequest,
        presentation_id: str,
        session_token: str,
        ai_model_name: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式生成演示文稿内容"""
        logger.ai_operation(
            operation="开始生成演示文稿内容",
            details={
                "presentation_id": presentation_id,
                "session_token": session_token,
                "slide_count": request.slide_count,
                "ai_model_name": ai_model_name
            }
        )
        
        # 生成大纲
        yield StatusUpdate("正在生成大纲...").to_dict()
        outline = await self.outline_generator.generate(request, ai_model_name)
        
        # 生成每一页幻灯片
        for slide_index, slide_info in enumerate(outline):
            yield StatusUpdate(f"正在生成第 {slide_index + 1} 页内容...").to_dict()
            
            # 生成幻灯片内容
            slide_content = await self.slide_generator.generate_slide_content(
                request, outline, slide_index, ai_model_name
            )
            
            yield ContentChunk(
                type="slide",
                chunk=slide_content,
                slide_index=slide_index
            ).to_dict()
            
            # 如果需要图片，生成图片
            if slide_info.get('needs_image', False):
                yield StatusUpdate(f"正在为第 {slide_index + 1} 页生成图片...").to_dict()
                
                image_prompt = slide_content.get('image_prompt', slide_info.get('title', ''))
                # 从请求中获取主题信息，如果没有则使用默认值
                theme_prompt = getattr(request, 'theme', None) or "professional business presentation"
                image_url = await self.image_generator.generate_image(
                    image_prompt, 
                    ai_model_name,
                    theme_prompt=theme_prompt
                )
                
                if image_url:
                    yield ContentChunk(
                        type="image",
                        chunk=image_url,
                        slide_index=slide_index,
                        element_type="image"
                    ).to_dict()
        
        yield StatusUpdate("演示文稿生成完成").to_dict()

    async def generate_outline_standalone(
        self,
        request: GenerationRequest,
        ai_model_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """独立生成幻灯片大纲"""
        return await self.outline_generator.generate(request, ai_model_name)

    async def generate_title_from_content(
        self,
        content: str,
        ai_model_name: Optional[str] = None
    ) -> str:
        """根据内容生成标题"""
        return await self.title_generator.generate_title_from_content(content, ai_model_name)

    async def generate_image_from_text(
        self,
        text_prompt: str,
        ai_model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None
    ) -> Optional[str]:
        """根据文字生成图片"""
        return await self.image_generator.generate_image(
            text_prompt, 
            ai_model_name,
            quality=quality,
            size=size,
            theme_prompt=theme_prompt
        )

    async def generate_titles(
        self,
        presentation_service,
        presentation_id: str,
        ai_model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成演示文稿标题和子标题"""
        return await self.title_generator.generate_presentation_titles(
            presentation_service,
            presentation_id,
            ai_model_name
        )