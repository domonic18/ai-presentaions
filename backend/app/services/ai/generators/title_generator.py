"""
标题生成器
"""

from typing import Optional, List, Dict, Any
from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.services.common import BaseGenerator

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
        presentation_service,
        presentation_id: str,
        ai_model_name: Optional[str] = None
    ) -> dict:
        """生成演示文稿标题和幻灯片标题"""
        # 获取演示文稿内容
        presentation = await presentation_service.get_presentation_by_id(presentation_id)
        if not presentation:
            raise ValueError(f"演示文稿 {presentation_id} 不存在")
        
        # 生成主标题
        main_title = await self._generate_main_title(presentation.get("summary", ""), ai_model_name)
        
        # 生成每张幻灯片的标题
        slide_titles = []
        for slide in presentation.get("slides", []):
            slide_content = slide.get("content", {})
            slide_title = await self._generate_slide_title(slide_content.get("content", ""), ai_model_name)
            slide_titles.append(slide_title)
        
        # 更新数据库
        await presentation_service.update_titles(presentation_id, main_title, slide_titles)
        
        return {
            "main_title": main_title,
            "slide_titles": slide_titles
        }

    async def _generate_main_title(self, summary: str, model_name: Optional[str] = None) -> str:
        """生成演示文稿主标题"""
        model_config = (
            self.get_text_model_by_name(model_name)
            if model_name else self.default_text_model
        )
        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")
        
        system_prompt = self.prompt_manager.render_system_prompt("presentation", "title_generation")
        user_prompt = self.prompt_manager.render_user_prompt("presentation", "title_generation", summary=summary)
        
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        
        # 简单处理返回文本作为标题
        return response_text.strip().split("\n")[0][:60]

    async def _generate_slide_title(self, content: str, model_name: Optional[str] = None) -> str:
        """生成单页幻灯片标题"""
        model_config = (
            self.get_text_model_by_name(model_name)
            if model_name else self.default_text_model
        )
        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")
        
        system_prompt = self.prompt_manager.render_system_prompt("presentation", "slide_title_generation")
        user_prompt = self.prompt_manager.render_user_prompt("presentation", "slide_title_generation", content=content)
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )
        return response_text.strip().split("\n")[0][:60]
