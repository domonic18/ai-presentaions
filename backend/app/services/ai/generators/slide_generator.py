"""
幻灯片内容生成器
"""

from typing import Dict, Any, List, Optional
from app.core.logging import get_logger
from app.schemas.presentation import GenerationRequest
from .base_generator import BaseGenerator

logger = get_logger(__name__)


class SlideGenerator(BaseGenerator):
    """幻灯片内容生成器"""
    
    async def generate_slide_content(
        self,
        request: GenerationRequest,
        outline: List[Dict[str, Any]],
        slide_index: int,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成单张幻灯片内容"""
        if slide_index >= len(outline):
            raise ValueError(f"幻灯片索引 {slide_index} 超出大纲范围")
        
        slide_outline = outline[slide_index]
        
        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name) 
            if model_name else self.default_text_model
        )
        
        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")
        
        # 渲染提示词
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "slide_content",
            language=request.language
        )
        
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "slide_content",
            title=request.title,
            slide_index=slide_index + 1,
            slide_title=slide_outline.get('title', ''),
            slide_points=slide_outline.get('points', []),
            needs_image=slide_outline.get('needs_image', False),
            language=request.language
        )
        
        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "presentation", "slide_content"
        )
        temperature = template_config.get('temperature', 0.7)
        max_tokens = template_config.get('max_tokens', 800)
        
        # 调用AI模型
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # 解析响应
        return self._parse_slide_content_response(response_text, slide_outline)
    
    def _parse_slide_content_response(self, content: str, outline: Dict[str, Any]) -> Dict[str, Any]:
        """解析幻灯片内容响应"""
        try:
            # 尝试解析JSON响应
            result = self._parse_json_response(content)
            
            # 验证必需字段
            if not isinstance(result, dict):
                raise ValueError("AI响应不是有效的JSON对象格式")
            
            # 检查必需字段
            required_fields = ["title", "content"]
            missing_fields = [field for field in required_fields if field not in result]
            if missing_fields:
                raise ValueError(f"AI响应缺少必需字段: {', '.join(missing_fields)}")
            
            # 验证字段类型和内容
            if not isinstance(result.get("title"), str) or not result["title"].strip():
                raise ValueError("标题字段必须是非空字符串")
            
            if not isinstance(result.get("content"), str) or not result["content"].strip():
                raise ValueError("内容字段必须是非空字符串")
            
            # 返回验证后的结果
            return {
                "title": result["title"].strip(),
                "content": result["content"].strip(),
                "image_prompt": result.get("image_prompt", "").strip() if result.get("image_prompt") else None,
                "notes": result.get("notes", "").strip() if result.get("notes") else None
            }
            
        except ValueError as e:
            # 记录详细的错误信息
            logger.error(
                message="幻灯片内容解析失败",
                extra_data={
                    "error": str(e),
                    "slide_title": outline.get("title", "unknown"),
                    "response_preview": content[:300] if content else "empty",
                    "response_length": len(content) if content else 0
                },
                operation="slide_content_parse_failed"
            )
            # 重新抛出异常，让上层处理
            raise ValueError(f"无法解析幻灯片内容响应: {str(e)}") 