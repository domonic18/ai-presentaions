"""
幻灯片大纲生成器
"""

from typing import Dict, Any, List, Optional
from app.core.logging import get_logger
from app.schemas.presentation import GenerationRequest
from .base_generator import BaseGenerator

logger = get_logger(__name__)


class OutlineGenerator(BaseGenerator):
    """幻灯片大纲生成器"""
    
    async def generate(
        self, 
        request: GenerationRequest,
        model_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """生成幻灯片大纲"""
        logger.ai_operation(
            operation="开始生成大纲",
            details={
                "slide_count": request.slide_count,
                "model_name": model_name,
                "title": request.title
            }
        )
        
        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name) 
            if model_name else self.default_text_model
        )
        
        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")
        
        # 渲染提示词
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "outline_generation",
            slide_count=request.slide_count,
            language=request.language
        )
        
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "outline_generation",
            title=request.title,
            description=request.description,
            input_content=request.input_content[:1000],
            slide_count=request.slide_count,
            language=request.language
        )
        
        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "presentation", "outline_generation"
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
        
        # 解析响应
        outline = self._parse_outline_response(response_text, request.slide_count)
        
        logger.ai_operation(
            operation="生成大纲成功",
            details={
                "outline_count": len(outline),
                "slide_count": request.slide_count
            }
        )
        
        return outline
    
    def _parse_outline_response(self, outline_text: str, slide_count: int) -> List[Dict[str, Any]]:
        """解析大纲响应"""
        outline_data = self._parse_json_response(outline_text)
        
        # 处理不同的响应格式
        if isinstance(outline_data, list):
            # 直接是数组格式
            return outline_data[:slide_count]
        elif isinstance(outline_data, dict):
            # 包装在对象中的格式
            if "slides" in outline_data:
                slides = outline_data["slides"]
                if isinstance(slides, list):
                    return slides[:slide_count]
            elif "outline" in outline_data:
                outline = outline_data["outline"]
                if isinstance(outline, list):
                    return outline[:slide_count]
            else:
                # 如果是单个对象，包装成数组
                return [outline_data]
        
        # 如果响应格式不符合预期，抛出异常
        raise ValueError("AI响应格式不正确，无法识别有效的大纲结构") 