"""
标题生成器
"""

from typing import Optional, List, Dict, Any
from app.core.logging import get_logger
from app.services.presentation import PresentationService
from .base_generator import BaseGenerator

logger = get_logger(__name__)


class TitleGenerator(BaseGenerator):
    """标题生成器"""

    async def generate_title_from_content(
        self,
        content: str,
        model_name: Optional[str] = None,
        language: str = "zh-CN"
    ) -> str:
        """根据文章内容生成标题"""
        logger.ai_operation(
            operation="开始生成内容标题",
            model_name=model_name,
            details={
                "content_length": len(content),
                "language": language
            }
        )

        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name)
            if model_name else self.default_text_model
        )

        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")

        # 使用prompt模板渲染提示词
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "content_title_generation",
            language=language
        )
        
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "content_title_generation",
            content=content[:1000],  # 限制内容长度，避免token过多
            language=language
        )

        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "presentation", "content_title_generation"
        )
        temperature = template_config.get('temperature', 0.8)
        max_tokens = template_config.get('max_tokens', 100)

        # 调用AI模型
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

        title = response_text.strip().strip('"').strip()

        logger.ai_operation(
            operation="生成内容标题成功",
            details={
                "generated_title": title[:50],
                "title_length": len(title)
            }
        )

        return title

    async def generate_multiple_titles(
        self,
        content: str,
        count: int = 5,
        model_name: Optional[str] = None,
        language: str = "zh-CN"
    ) -> List[str]:
        """生成多个候选标题"""
        titles = []
        for i in range(count):
            title = await self.generate_title_from_content(content, model_name, language)
            titles.append(title)
        return titles

    async def generate_presentation_titles(
        self,
        presentation_service: PresentationService,
        presentation_id: str,
        model_name: Optional[str] = None,
        language: str = "zh-CN"
    ) -> Dict[str, Any]:
        """根据演示文稿内容生成主标题和子标题"""
        logger.ai_operation(
            operation="开始生成演示文稿标题",
            model_name=model_name,
            details={
                "presentation_id": presentation_id,
                "language": language
            }
        )

        # 获取演示文稿详情
        # 由于没有用户ID，我们直接使用get_by_id获取演示文稿，然后获取幻灯片
        presentation = await presentation_service.get_by_id(presentation_id)
        if not presentation:
            raise ValueError("演示文稿不存在")
        
        slides = await presentation_service.get_slides(presentation_id)

        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name)
            if model_name else self.default_text_model
        )

        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")

        # 渲染提示词
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "title_generation",
            language=language
        )

        # 准备幻灯片数据
        slides_data = []
        for slide in slides:
            slide_data = {}
            if isinstance(slide.content, dict):
                slide_data = {
                    "title": slide.content.get("title", ""),
                    "content": slide.content.get("content", ""),
                    "items": slide.content.get("items", [])
                }
            slides_data.append(slide_data)

        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "title_generation",
            presentation_title=presentation.title,
            slide_count=len(slides),
            language=language,
            slides=slides_data
        )

        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "presentation", "title_generation"
        )
        temperature = template_config.get('temperature', 0.7)
        max_tokens = template_config.get('max_tokens', 1000)

        # 调用AI模型
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )

        # 解析JSON响应
        try:
            result = self._parse_json_response(response_text)

            # 验证结果格式
            if not isinstance(result, dict) or "title" not in result or "slide_titles" not in result:
                raise ValueError("AI返回格式不正确")

            # 确保子标题数量与幻灯片数量一致
            slide_count = len(slides)
            slide_titles = result["slide_titles"]
            if len(slide_titles) != slide_count:
                # 调整子标题数量
                if len(slide_titles) > slide_count:
                    slide_titles = slide_titles[:slide_count]
                else:
                    # 补充不足的子标题
                    for i in range(len(slide_titles), slide_count):
                        slide_titles.append(f"第{i+1}页")

            result["slide_titles"] = slide_titles

            logger.ai_operation(
                operation="生成演示文稿标题成功",
                details={
                    "main_title": result["title"][:50],
                    "slide_count": len(result["slide_titles"]),
                    "presentation_id": presentation_id
                }
            )

            return result

        except Exception as e:
            # 如果解析失败，返回fallback结果
            logger.warning(
                message="标题生成解析失败，使用fallback",
                operation="title_generation_fallback",
                exception=e,
                extra_data={
                    "presentation_id": presentation_id,
                    "response_preview": response_text[:200]
                }
            )

            # 生成fallback标题
            fallback_title = presentation.title or "演示文稿"
            fallback_slide_titles = [f"第{i+1}页" for i in range(len(slides))]

            return {
                "title": fallback_title,
                "slide_titles": fallback_slide_titles
            }
