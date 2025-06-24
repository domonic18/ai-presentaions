"""
基础生成器类
"""

import json
from typing import Dict, Any, Optional
from app.core.logging import get_logger
from app.prompts import get_prompt_manager
from ..base import BaseAIClient, ModelConfig

logger = get_logger(__name__)


class BaseGenerator(BaseAIClient):
    """基础生成器类，封装通用的AI生成逻辑"""
    
    def __init__(self):
        super().__init__()
        self.prompt_manager = get_prompt_manager()
    
    async def _call_ai_model(
        self,
        model_config: ModelConfig,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """调用AI模型生成内容，包含MLflow追踪"""
        # 使用模型配置中的参数，如果没有传入具体值的话
        actual_temperature = temperature if temperature is not None else model_config.temperature
        actual_max_tokens = max_tokens if max_tokens is not None else model_config.max_tokens
        
        # 确保MLflow已初始化
        if self.mlflow_tracker.is_initialized:
            # 安全地开始一个嵌套的MLflow运行用于这次AI调用
            run_name = f"{model_config.name}_{self.__class__.__name__}"
            run = self.mlflow_tracker.start_nested_run(run_name=run_name)
            
            try:
                # 只有在成功启动运行时才记录参数
                if run:
                    # 记录调用参数
                    self.mlflow_tracker.log_params({
                        "model_name": model_config.name,
                        "model_provider": model_config.provider,
                        "temperature": actual_temperature,
                        "max_tokens": actual_max_tokens,
                        "generator_class": self.__class__.__name__
                    })
                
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
                
                # 只有在成功启动运行时才记录指标
                if run:
                    # 记录响应指标
                    content = response.choices[0].message.content
                    self.mlflow_tracker.log_metrics({
                        "response_length": len(content) if content else 0,
                        "prompt_tokens": response.usage.prompt_tokens if hasattr(response, 'usage') and response.usage else 0,
                        "completion_tokens": response.usage.completion_tokens if hasattr(response, 'usage') and response.usage else 0,
                        "total_tokens": response.usage.total_tokens if hasattr(response, 'usage') and response.usage else 0
                    })
                
                return response.choices[0].message.content
                
            finally:
                # 只有在成功启动运行时才结束运行
                if run:
                    self.mlflow_tracker.end_run()
        else:
            # 如果MLflow未初始化，直接调用模型
            logger.warning(
                message="MLflow未初始化，AI调用将不被追踪",
                extra_data={"model_name": model_config.name},
                operation="ai_call_no_tracking"
            )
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
            return response.choices[0].message.content
    
    def _parse_json_response(self, response_text: str) -> Any:
        """解析JSON响应，支持markdown代码块清理和格式修复"""
        try:
            # 清理响应文本，移除markdown代码块标记
            cleaned_text = response_text.strip()
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:]
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
            cleaned_text = cleaned_text.strip()
            
            # 尝试修复常见的JSON格式问题
            if cleaned_text.count('{') > cleaned_text.count('}'):
                missing_braces = cleaned_text.count('{') - cleaned_text.count('}')
                cleaned_text += '}' * missing_braces
            
            if cleaned_text.count('[') > cleaned_text.count(']'):
                missing_brackets = cleaned_text.count('[') - cleaned_text.count(']')
                cleaned_text += ']' * missing_brackets
            
            return json.loads(cleaned_text)
            
        except json.JSONDecodeError as e:
            logger.warning(
                message="JSON解析失败，使用容错解析",
                extra_data={
                    "error": str(e), 
                    "text_preview": response_text[:300],
                    "text_length": len(response_text)
                },
                operation="json_parse_fallback"
            )
            # 容错解析 - 尝试提取可能的JSON部分
            return self._fallback_json_parse(response_text)
    
    def _fallback_json_parse(self, response_text: str) -> Any:
        """容错JSON解析 - 当正常JSON解析失败时使用"""
        import re
        
        # 尝试找到JSON对象
        json_patterns = [
            r'\{.*\}',  # 匹配对象
            r'\[.*\]',  # 匹配数组
        ]
        
        for pattern in json_patterns:
            matches = re.findall(pattern, response_text, re.DOTALL)
            for match in matches:
                try:
                    # 尝试修复常见的JSON问题
                    fixed_json = self._fix_common_json_issues(match)
                    return json.loads(fixed_json)
                except json.JSONDecodeError:
                    continue
        
        # 如果所有方法都失败了，返回None或者抛出异常
        logger.error(
            message="容错JSON解析也失败",
            extra_data={"text_preview": response_text[:300]},
            operation="json_parse_complete_failure"
        )
        raise ValueError("无法解析AI响应为有效的JSON格式")
    
    def _fix_common_json_issues(self, json_text: str) -> str:
        """修复常见的JSON格式问题"""
        import re
        
        # 修复常见问题
        fixed = json_text
        
        # 修复缺少引号的属性名（比如：title: -> "title":）
        fixed = re.sub(r'(\w+):', r'"\1":', fixed)
        
        # 修复已经有引号但格式不对的情况
        fixed = re.sub(r'""(\w+)":', r'"\1":', fixed)
        
        # 修复单引号为双引号
        fixed = re.sub(r"'([^']*)'", r'"\1"', fixed)
        
        # 移除尾部逗号
        fixed = re.sub(r',(\s*[}\]])', r'\1', fixed)
        
        # 确保boolean值小写
        fixed = re.sub(r'\bTrue\b', 'true', fixed)
        fixed = re.sub(r'\bFalse\b', 'false', fixed)
        fixed = re.sub(r'\bNone\b', 'null', fixed)
        
        return fixed 