"""
文本生成器基类
"""

import json
import time
from typing import Any, Optional
import mlflow
from app.core.logging import get_logger
from app.prompts import get_prompt_manager
from app.services.common import BaseAIClient

logger = get_logger(__name__)


class TextGenerator(BaseAIClient):
    """文本生成器基类，封装通用的文本AI生成逻辑"""

    def __init__(self):
        super().__init__()
        self.prompt_manager = get_prompt_manager()

    @mlflow.trace(span_type="LLM")
    async def _call_ai_model(
        self,
        system_prompt: str,
        user_prompt: str,
        model_name: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """调用AI模型生成内容，自动处理模型配置获取"""
        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name) 
            if model_name else self.default_text_model
        )
        
        if not model_config:
            error_msg = f"没有可用的文本生成模型配置。请求的模型: {model_name}, 可用模型: {[m.name for m in self.text_models]}"
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        # 使用模型配置中的参数
        actual_temperature = temperature if temperature is not None else model_config.temperature
        actual_max_tokens = max_tokens if max_tokens is not None else model_config.max_tokens

        # 调用AI模型
        client = model_config.get_client()
        response = await client.chat.completions.create(
            model=model_config.name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=actual_temperature,
            max_tokens=actual_max_tokens
        )

        content = response.choices[0].message.content
        return content

    def _parse_json_response(self, response_text: str) -> Any:
        """解析JSON响应，采用清晰的错误处理策略"""
        if not response_text or not response_text.strip():
            raise ValueError("AI响应为空，无法解析")
        
        # 清理响应文本，移除常见的markdown标记
        cleaned_text = self._clean_response_text(response_text)
        
        try:
            # 尝试直接解析JSON
            return json.loads(cleaned_text)
        except json.JSONDecodeError as e:
            # 记录解析失败的详细信息
            logger.error(
                message="JSON解析失败",
                extra_data={
                    "error": str(e),
                    "error_position": f"line {e.lineno}, column {e.colno}" if hasattr(e, 'lineno') else "unknown",
                    "response_preview": response_text[:500],
                    "cleaned_preview": cleaned_text[:500],
                    "response_length": len(response_text)
                },
                operation="json_parse_failed"
            )
            # 直接抛出异常，不进行复杂的容错处理
            raise ValueError(f"AI返回的内容不是有效的JSON格式: {str(e)}") from e
    
    def _clean_response_text(self, response_text: str) -> str:
        """清理响应文本，移除markdown代码块标记"""
        cleaned = response_text.strip()
        
        # 移除markdown代码块标记
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        elif cleaned.startswith("```"):
            cleaned = cleaned[3:]
        
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        
        return cleaned.strip()