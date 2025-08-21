"""
基础生成器类（从 services/ai/generators/base_generator.py 迁移）
"""

import json
import mlflow
from typing import Any, Optional
from app.core.logging import get_logger
from app.prompts import get_prompt_manager
from .base import BaseAIClient
from .models import ModelConfig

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
        """调用AI模型生成内容，使用嵌套运行避免参数冲突"""
        # 使用模型配置中的参数，如果没有传入具体值的话
        actual_temperature = temperature if temperature is not None else model_config.temperature
        actual_max_tokens = max_tokens if max_tokens is not None else model_config.max_tokens

        # 为每次AI调用创建独立的嵌套运行，避免参数冲突
        if self.mlflow_tracker.is_initialized:
            # 创建唯一的运行名称
            import time
            run_name = f"{model_config.name}_{self.__class__.__name__}_{int(time.time()*1000) % 10000}"
            run = self.mlflow_tracker.start_nested_run(run_name=run_name)
            
            try:
                # 只有在成功启动运行时才记录参数
                if run:
                                         # 记录调用参数到嵌套运行中
                    self.mlflow_tracker.log_params({
                        "model_name": model_config.name,
                        "model_provider": model_config.provider,
                        "temperature": actual_temperature,
                        "max_tokens": actual_max_tokens,
                        "generator_class": self.__class__.__name__,
                        "system_prompt_length": len(system_prompt),
                        "user_prompt_length": len(user_prompt)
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

                # 记录响应结果到嵌套运行
                content = response.choices[0].message.content
                usage = response.usage if hasattr(response, 'usage') and response.usage else None
                
                if run:
                    self.mlflow_tracker.log_metrics({
                        "response_length": len(content) if content else 0,
                        "prompt_tokens": usage.prompt_tokens if usage else 0,
                        "completion_tokens": usage.completion_tokens if usage else 0,
                        "total_tokens": usage.total_tokens if usage else 0
                    })

                return content

            except Exception as e:
                # 记录错误到嵌套运行
                if run:
                    self.mlflow_tracker.log_params({"error": str(e)})
                raise e
            finally:
                # 确保结束嵌套运行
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
    
    async def _call_ai_model_with_tracking(
        self,
        model_config: ModelConfig,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """调用AI模型生成内容，包含MLflow Tracking（旧版本兼容）"""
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
                    usage = response.usage if hasattr(response, 'usage') and response.usage else None
                    self.mlflow_tracker.log_metrics({
                        "response_length": len(content) if content else 0,
                        "prompt_tokens": usage.prompt_tokens if usage else 0,
                        "completion_tokens": usage.completion_tokens if usage else 0,
                        "total_tokens": usage.total_tokens if usage else 0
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
            raise ValueError(f"AI返回的内容不是有效的JSON格式: {str(e)}")
    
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
