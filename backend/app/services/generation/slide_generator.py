"""
幻灯片内容生成器
"""

from typing import Dict, Any, List, Optional
from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from .text_generator import TextGenerator

logger = get_logger(__name__)


class SlideGenerator(TextGenerator):
    """幻灯片内容生成器"""
    
    async def generate_slide_content(
        self,
        request: PresentationGenerationRequest,
        outline: List[Dict[str, Any]],
        slide_index: int,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成单张幻灯片内容"""
        if slide_index >= len(outline):
            raise ValueError(f"幻灯片索引 {slide_index} 超出大纲范围")
        
        slide_outline = outline[slide_index]
        
        # 渲染提示词 - 使用slide_content模板但适配XML输出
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
            language=request.language,
            tone=request.tone
        )
        
        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "presentation", "slide_content"
        )
        temperature = template_config.get('temperature', 0.7)
        max_tokens = template_config.get('max_tokens', 800)
        
        # 调用AI模型 - 使用优化后的方法，不再需要传递model_config
        response_text = await self._call_ai_model(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # 解析响应
        return self._parse_slide_content_response(response_text, slide_outline)
    
    def _parse_slide_content_response(self, content: str, outline: Dict[str, Any]) -> Dict[str, Any]:
        """解析幻灯片内容响应 - 支持XML格式"""
        try:
            # 清理响应内容，移除可能的标记和多余空格
            cleaned_content = content.strip()
            
            # 验证XML内容基本格式
            if not cleaned_content:
                raise ValueError("AI响应内容为空")
            
            if not cleaned_content.startswith('<') or not cleaned_content.endswith('>'):
                raise ValueError("AI响应不是有效的XML格式")
            
            # 从大纲中获取标题，因为XML响应不包含单独的标题字段
            slide_title = outline.get("title", f"幻灯片 {outline.get('slide_index', 0) + 1}")
            
            # 提取图片提示词（如果存在）
            image_prompt = None
            if '<IMG query="' in cleaned_content:
                # 尝试提取图片查询
                start_idx = cleaned_content.find('<IMG query="') + len('<IMG query="')
                end_idx = cleaned_content.find('"', start_idx)
                if start_idx > 0 and end_idx > start_idx:
                    image_prompt = cleaned_content[start_idx:end_idx].strip()
            
            # 返回XML格式的内容
            return {
                "title": slide_title,
                "content": cleaned_content,
                "image_prompt": image_prompt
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
            raise ValueError(f"无法解析幻灯片内容响应: {str(e)}") from e