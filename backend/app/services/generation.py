"""
AI生成服务
提供幻灯片内容生成、大纲生成和图像生成功能
"""

import json
from typing import Dict, Any, Optional, List, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import ImageGenerationRequest
from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.ai.generators.outline_generator import OutlineGenerator
from app.services.ai.generators.slide_generator import SlideGenerator
from app.services.ai.generators.image_generator import ImageGenerator

logger = get_logger(__name__)


class GenerationService:
    """AI生成服务 - 统一的生成服务接口"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ai_service = PresentationAIService()
        self.outline_generator = OutlineGenerator()
        self.slide_generator = SlideGenerator()
        self.image_generator = ImageGenerator()

    async def generate_slides_xml(
        self,
        user_id: str,
        title: str,
        outline: List[str],
        language: str,
        tone: str = "professional"
    ) -> AsyncGenerator[str, None]:
        """
        生成XML格式的幻灯片内容 - 兼容前端API
        
        Args:
            user_id: 用户ID
            title: 演示文稿标题
            outline: 大纲列表
            language: 语言
            tone: 语调风格
            
        Yields:
            str: 流式返回的XML内容片段
        """
        logger.info(
            message="开始生成XML幻灯片内容",
            extra_data={
                "title": title,
                "outline_count": len(outline),
                "language": language,
                "tone": tone
            },
            user_id=user_id,
            operation="generate_slides_xml"
        )
        
        try:
            # 格式化大纲
            outline_formatted = "\n\n".join(outline)
            slide_count = len(outline)
            
            # 获取模型配置
            model_config = self.slide_generator.get_text_model_by_name("GPT-4o") or self.slide_generator.default_text_model
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 渲染prompt模板
            system_prompt = self.slide_generator.prompt_manager.render_system_prompt(
                "presentation", "slide_xml_generation",
                language=language
            )
            
            user_prompt = self.slide_generator.prompt_manager.render_user_prompt(
                "presentation", "slide_xml_generation",
                title=title,
                outline_formatted=outline_formatted,
                language=language,
                tone=tone,
                slide_count=slide_count
            )
            
            # 获取模板配置
            template_config = self.slide_generator.prompt_manager.get_template_config(
                "presentation", "slide_xml_generation"
            )
            temperature = template_config.get('temperature', 0.7)
            max_tokens = template_config.get('max_tokens', 8192)
            
            # 调用AI模型生成内容
            response_text = await self.slide_generator._call_ai_model(
                model_config=model_config,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 流式返回结果（模拟流式输出）
            if response_text:
                # 将长文本分块流式返回
                chunk_size = 100
                for i in range(0, len(response_text), chunk_size):
                    chunk = response_text[i:i + chunk_size]
                    yield chunk
                    
        except Exception as e:
            logger.error(
                message="XML幻灯片生成失败",
                operation="generate_slides_xml_error",
                exception=e,
                extra_data={
                    "title": title,
                    "outline_count": len(outline)
                },
                user_id=user_id
            )
            # 返回错误信息
            yield f"Error: {str(e)}"

    async def generate_outline_markdown(
        self,
        user_id: str,
        prompt: str,
        number_of_cards: int,
        language: str
    ) -> AsyncGenerator[str, None]:
        """
        生成Markdown格式的大纲 - 兼容前端API
        
        Args:
            user_id: 用户ID
            prompt: 生成提示
            number_of_cards: 幻灯片数量
            language: 语言
            
        Yields:
            str: 流式返回的Markdown大纲片段
        """
        logger.info(
            message="开始生成Markdown大纲",
            extra_data={
                "prompt": prompt[:100],  # 只记录前100个字符
                "number_of_cards": number_of_cards,
                "language": language
            },
            user_id=user_id,
            operation="generate_outline_markdown"
        )
        
        try:
            # 获取模型配置
            model_config = self.outline_generator.get_text_model_by_name("GPT-4o-mini") or self.outline_generator.default_text_model
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 渲染prompt模板
            system_prompt = self.outline_generator.prompt_manager.render_system_prompt(
                "presentation", "outline_markdown_generation",
                language=language
            )
            
            user_prompt = self.outline_generator.prompt_manager.render_user_prompt(
                "presentation", "outline_markdown_generation",
                prompt=prompt,
                number_of_cards=number_of_cards,
                language=language
            )
            
            # 获取模板配置
            template_config = self.outline_generator.prompt_manager.get_template_config(
                "presentation", "outline_markdown_generation"
            )
            temperature = template_config.get('temperature', 0.7)
            max_tokens = template_config.get('max_tokens', 4096)
            
            # 调用AI模型生成内容
            response_text = await self.outline_generator._call_ai_model(
                model_config=model_config,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 流式返回结果（模拟流式输出）
            if response_text:
                # 将长文本分块流式返回
                chunk_size = 100
                for i in range(0, len(response_text), chunk_size):
                    chunk = response_text[i:i + chunk_size]
                    yield chunk
                    
        except Exception as e:
            logger.error(
                message="Markdown大纲生成失败",
                operation="generate_outline_markdown_error",
                exception=e,
                extra_data={
                    "prompt": prompt[:100],
                    "number_of_cards": number_of_cards
                },
                user_id=user_id
            )
            # 返回错误信息
            yield f"Error: {str(e)}"

    async def generate_image(
        self,
        user_id: str,
        image_request: ImageGenerationRequest
    ) -> Dict[str, Any]:
        """
        生成图像 - 兼容前端API
        
        Args:
            user_id: 用户ID
            image_request: 图像生成请求
            
        Returns:
            Dict[str, Any]: 生成结果
        """
        logger.info(
            message="开始生成图像",
            extra_data={
                "prompt": image_request.prompt[:100],  # 只记录前100个字符
                "model": image_request.model,
                "width": image_request.width,
                "height": image_request.height
            },
            user_id=user_id,
            operation="generate_image"
        )
        
        try:
            # 使用图像生成器
            result = await self.image_generator.generate_image(
                prompt=image_request.prompt,
                model=image_request.model,
                width=image_request.width,
                height=image_request.height,
                user_id=user_id
            )
            
            logger.info(
                message="图像生成成功",
                extra_data={
                    "image_id": result.get("image_id"),
                    "url": result.get("url", "")[:100]  # 只记录URL前100个字符
                },
                user_id=user_id,
                operation="generate_image_success"
            )
            
            return result
            
        except Exception as e:
            logger.error(
                message="图像生成失败",
                operation="generate_image_error",
                exception=e,
                extra_data={
                    "prompt": image_request.prompt[:100],
                    "model": image_request.model
                },
                user_id=user_id
            )
            raise e 