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
        tone: str = "professional",
        model: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        生成XML格式的幻灯片内容 - 兼容前端API
        
        Args:
            user_id: 用户ID
            title: 演示文稿标题
            outline: 大纲列表
            language: 语言
            tone: 语调风格
            model: 指定使用的AI模型名称
            
        Yields:
            str: 流式返回的XML内容片段
        """
        logger.info(
            message="开始生成XML幻灯片内容",
            extra_data={
                "title": title,
                "outline_count": len(outline),
                "language": language,
                "tone": tone,
                "model": model,
                "model_source": "用户指定" if model else "系统默认"
            },
            user_id=user_id,
            operation="generate_slides_xml"
        )
        
        try:
            # 格式化大纲
            outline_formatted = "\n\n".join(outline)
            slide_count = len(outline)
            
            # 🔍 修改模型配置获取逻辑 - 优先使用用户指定的模型
            if model:
                # 使用用户指定的模型
                model_config = self.slide_generator.get_text_model_by_name(model)
                if not model_config:
                    logger.warning(
                        message=f"用户指定的模型 '{model}' 不可用，fallback到默认模型",
                        extra_data={"requested_model": model},
                        user_id=user_id,
                        operation="model_fallback"
                    )
                    model_config = self.slide_generator.default_text_model
            else:
                # 没有指定模型，使用默认模型
                logger.info(
                    message="未指定模型，使用默认模型",
                    user_id=user_id,
                    operation="use_default_model"
                )
                model_config = self.slide_generator.default_text_model
            
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 🔍 添加调试信息 - 记录实际使用的模型
            actual_model_name = model_config.name
            logger.info(
                message=f"实际使用的模型: {actual_model_name}",
                extra_data={
                    "actual_model": actual_model_name,
                    "requested_model": model,
                    "model_provider": model_config.provider
                },
                user_id=user_id,
                operation="model_selection_final"
            )
            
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
                    
            logger.info(
                message="XML幻灯片内容生成成功",
                extra_data={
                    "response_length": len(response_text) if response_text else 0,
                    "model_used": actual_model_name
                },
                user_id=user_id,
                operation="slides_xml_generation_success"
            )
            
        except Exception as e:
            logger.error(
                message="XML幻灯片生成失败",
                exception=e,
                extra_data={
                    "title": title,
                    "requested_model": model,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                operation="generate_slides_xml_error"
            )
            raise

    async def generate_outline_markdown(
        self,
        user_id: str,
        prompt: str,
        number_of_cards: int,
        language: str,
        model: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        """
        生成Markdown格式的大纲 - 兼容前端API
        
        Args:
            user_id: 用户ID
            prompt: 演示文稿主题描述
            number_of_cards: 幻灯片数量
            language: 语言
            model: 指定使用的AI模型名称
            
        Yields:
            str: 流式返回的Markdown内容片段
        """
        logger.info(
            message="开始生成Markdown大纲",
            extra_data={
                "prompt": prompt[:100],
                "number_of_cards": number_of_cards,
                "language": language,
                "model": model,
                "model_source": "用户指定" if model else "系统默认"
            },
            user_id=user_id,
            operation="generate_outline_markdown"
        )
        
        try:
            # 🔍 修改模型配置获取逻辑 - 优先使用用户指定的模型
            if model:
                # 使用用户指定的模型
                model_config = self.outline_generator.get_text_model_by_name(model)
                if not model_config:
                    logger.warning(
                        message=f"用户指定的模型 '{model}' 不可用，fallback到默认模型",
                        extra_data={"requested_model": model},
                        user_id=user_id,
                        operation="model_fallback"
                    )
                    model_config = self.outline_generator.default_text_model
            else:
                # 没有指定模型，使用默认模型
                logger.info(
                    message="未指定模型，使用默认模型",
                    user_id=user_id,
                    operation="use_default_model"
                )
                model_config = self.outline_generator.default_text_model
                
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 🔍 添加调试信息 - 记录实际使用的模型
            actual_model_name = model_config.name
            logger.info(
                message=f"实际使用的模型: {actual_model_name}",
                extra_data={
                    "actual_model": actual_model_name,
                    "requested_model": model,
                    "model_provider": model_config.provider
                },
                user_id=user_id,
                operation="model_selection_final"
            )
            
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
                    
            logger.info(
                message="Markdown大纲生成成功",
                extra_data={
                    "response_length": len(response_text) if response_text else 0,
                    "model_used": actual_model_name
                },
                user_id=user_id,
                operation="outline_markdown_generation_success"
            )
            
        except Exception as e:
            logger.error(
                message="Markdown大纲生成失败",
                exception=e,
                extra_data={
                    "prompt": prompt[:100],
                    "requested_model": model,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                user_id=user_id,
                operation="generate_outline_markdown_error"
            )
            raise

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
                "model": image_request.ai_model_name,
                "width": image_request.width,
                "height": image_request.height
            },
            user_id=user_id,
            operation="generate_image"
        )
        
        try:
            # 使用图像生成器
            size = f"{image_request.width}x{image_request.height}" if image_request.width and image_request.height else None
            image_url = await self.image_generator.generate_image(
                image_prompt=image_request.prompt,
                model_name=image_request.ai_model_name,
                quality=image_request.quality,
                size=size,
                theme_prompt=image_request.theme_prompt
            )
            
            # 构造返回结果
            result = {
                "image_id": None,  # 暂时没有image_id
                "url": image_url,
                "status": "success" if image_url else "failed"
            }
            
            logger.info(
                message="图像生成成功",
                extra_data={
                    "image_id": result.get("image_id"),
                    "url": image_url[:100] if image_url else ""  # 只记录URL前100个字符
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
                    "model": image_request.ai_model_name
                },
                user_id=user_id
            )
            raise e 