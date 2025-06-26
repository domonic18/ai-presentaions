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
            model_name=model_name,
            details={
                "slide_count": request.slide_count,
                "title": request.title
            }
        )
        
        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name) 
            if model_name else self.default_text_model
        )
        
        # 添加详细的调试信息
        logger.info(
            message="大纲生成器模型配置状态",
            extra_data={
                "requested_model": model_name,
                "found_model": model_config.name if model_config else None,
                "default_model": self.default_text_model.name if self.default_text_model else None,
                "available_models": [m.name for m in self.text_models],
                "total_models": len(self.text_models)
            },
            operation="outline_generator_model_debug"
        )
        
        if not model_config:
            error_msg = f"没有可用的文本生成模型配置。请求的模型: {model_name}, 可用模型: {[m.name for m in self.text_models]}"
            logger.error(
                message=error_msg,
                extra_data={"requested_model": model_name},
                operation="outline_generator_no_model"
            )
            raise ValueError(error_msg)
        
        # 渲染提示词
        system_prompt = self.prompt_manager.render_system_prompt(
            "presentation", "outline_generation",
            slide_count=request.slide_count,
            language=request.language
        )
        
        user_prompt = self.prompt_manager.render_user_prompt(
            "presentation", "outline_generation",
            title=request.title,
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
        try:
            outline_data = self._parse_json_response(outline_text)
            
            # 验证响应格式
            if not isinstance(outline_data, list):
                raise ValueError("AI响应必须是JSON数组格式")
            
            # 验证数组长度
            if len(outline_data) != slide_count:
                raise ValueError(f"大纲数量不匹配：期望{slide_count}张，实际{len(outline_data)}张")
            
            # 验证每个大纲项的格式
            validated_outline = []
            for i, item in enumerate(outline_data):
                if not isinstance(item, dict):
                    raise ValueError(f"第{i+1}张幻灯片大纲不是有效的对象格式")
                
                # 检查必需字段
                required_fields = ["title", "points", "needs_image", "slide_type"]
                missing_fields = [field for field in required_fields if field not in item]
                if missing_fields:
                    raise ValueError(f"第{i+1}张幻灯片大纲缺少必需字段: {', '.join(missing_fields)}")
                
                # 验证字段类型和内容
                if not isinstance(item.get("title"), str) or not item["title"].strip():
                    raise ValueError(f"第{i+1}张幻灯片标题必须是非空字符串")
                
                if not isinstance(item.get("points"), list) or len(item["points"]) == 0:
                    raise ValueError(f"第{i+1}张幻灯片要点必须是非空数组")
                
                if not isinstance(item.get("needs_image"), bool):
                    raise ValueError(f"第{i+1}张幻灯片needs_image必须是布尔值")
                
                # 验证slide_type是整数或可转换为整数的字符串
                slide_type = item.get("slide_type")
                if isinstance(slide_type, str) and slide_type.isdigit():
                    slide_type = int(slide_type)
                elif isinstance(slide_type, int):
                    pass
                else:
                    raise ValueError(f"第{i+1}张幻灯片slide_type必须是整数或可转换为整数的字符串")
                
                # 验证slide_type的取值范围
                if not (1 <= slide_type <= 9):
                    raise ValueError(f"第{i+1}张幻灯片slide_type必须在1-9范围内")
                
                # 构建验证后的大纲项
                validated_item = {
                    "slide_index": i,  # 添加slide_index字段
                    "title": item["title"].strip(),
                    "points": [point.strip() for point in item["points"] if isinstance(point, str) and point.strip()],
                    "needs_image": item["needs_image"],
                    "slide_type": slide_type  # 确保是整数类型
                }
                
                # 确保要点不为空
                if len(validated_item["points"]) == 0:
                    raise ValueError(f"第{i+1}张幻灯片要点不能为空")
                
                validated_outline.append(validated_item)
            
            return validated_outline
            
        except ValueError as e:
            # 记录详细的错误信息
            logger.error(
                message="大纲解析失败",
                extra_data={
                    "error": str(e),
                    "expected_slide_count": slide_count,
                    "response_preview": outline_text[:500] if outline_text else "empty",
                    "response_length": len(outline_text) if outline_text else 0
                },
                operation="outline_parse_failed"
            )
            # 重新抛出异常，让上层处理
            raise ValueError(f"无法解析大纲响应: {str(e)}") 