"""
图片生成器 - 使用MLflow Tracing进行观察性
"""

import mlflow
from typing import Optional
from app.core.logging import get_logger
from ..base import BaseAIClient

logger = get_logger(__name__)


class ImageGenerator(BaseAIClient):
    """图片生成器 - 使用MLflow Tracing"""
    
    def __init__(self):
        super().__init__()
        from app.prompts import get_prompt_manager
        self.prompt_manager = get_prompt_manager()
    
    @mlflow.trace(name="generate_image", span_type="CHAIN")
    async def generate_image(
        self,
        image_prompt: str,
        model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None
    ) -> Optional[str]:
        """生成图片 - 使用MLflow Tracing记录整个过程"""
        
        # 记录输入参数
        mlflow.set_tag("operation", "image_generation")
        mlflow.set_tag("requested_model", model_name or "default")
        mlflow.log_param("original_prompt", image_prompt)
        mlflow.log_param("theme_prompt", theme_prompt or "professional business presentation")
        mlflow.log_param("quality", quality or "standard")
        mlflow.log_param("size", size or "1024x1024")
        
        logger.ai_operation(
            operation="开始生成图片",
            model_name=model_name,
            details={
                "prompt_length": len(image_prompt),
                "prompt_preview": image_prompt[:100]
            }
        )
        
        # 获取模型配置
        model_config = (
            self.get_image_model_by_name(model_name) 
            if model_name else self.default_image_model
        )
        
        if not model_config:
            mlflow.set_tag("error", "no_model_config")
            logger.warning(
                message="没有可用的图像生成模型配置",
                operation="image_generation_no_model"
            )
            return None
        
        # 记录实际使用的模型
        mlflow.set_tag("actual_model", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        
        try:
            # 优化提示词
            enhanced_prompt = await self._enhance_prompt(image_prompt, theme_prompt)
            
            # 调用图像生成API
            image_url = await self._call_image_api(model_config, enhanced_prompt, quality, size)
            
            # 记录成功结果
            mlflow.log_metric("success", 1.0)
            mlflow.log_metric("has_result", 1.0 if image_url else 0.0)
            if image_url:
                mlflow.set_tag("result_url_prefix", image_url[:50])
            
            logger.ai_operation(
                operation="图片生成成功",
                model_name=model_config.name,
                details={
                    "original_prompt": image_prompt,
                    "enhanced_prompt_length": len(enhanced_prompt),
                    "generated_url": image_url[:100] if image_url else None
                }
            )
            
            return image_url
            
        except Exception as e:
            # 记录错误
            mlflow.set_tag("error", str(e))
            mlflow.log_metric("success", 0.0)
            
            logger.error(
                message="图片生成失败",
                extra_data={
                    "error": str(e),
                    "model_name": model_config.name,
                    "prompt": image_prompt[:100]
                },
                operation="image_generation_failed",
                exception=e
            )
            return None
    
    @mlflow.trace(name="enhance_prompt", span_type="TRANSFORMATION")
    async def _enhance_prompt(self, image_prompt: str, theme_prompt: Optional[str]) -> str:
        """优化图片提示词"""
        
        # 记录输入
        mlflow.log_param("original_prompt_length", len(image_prompt))
        mlflow.log_param("theme", theme_prompt or "professional business presentation")
        
        # 获取模板配置
        template_config = self.prompt_manager.get_template_config(
            "image", "image_generation"
        )
        
        # 使用prompt管理器优化图片提示词
        enhanced_prompt = self.prompt_manager.render_user_prompt(
            "image", "image_generation",
            image_prompt=image_prompt,
            theme_prompt=theme_prompt or "professional business presentation"
        )
        
        # 记录输出
        mlflow.log_param("enhanced_prompt_length", len(enhanced_prompt))
        mlflow.set_tag("enhancement_applied", "true")
        
        return enhanced_prompt
    
    @mlflow.trace(name="call_image_api", span_type="LLM")
    async def _call_image_api(
        self, 
        model_config, 
        prompt: str, 
        quality: Optional[str] = None, 
        size: Optional[str] = None
    ) -> Optional[str]:
        """调用图像生成API - 纯MLflow Tracing实现"""
        
        # 记录API调用参数
        mlflow.set_tag("model_name", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        mlflow.log_param("final_prompt", prompt[:200])  # 只记录前200字符
        mlflow.log_param("prompt_length", len(prompt))
        mlflow.log_param("image_size", size or model_config.size)
        mlflow.log_param("quality", quality or model_config.quality)
        
        try:
            # 调用图像生成API
            client = model_config.get_client()
            response = await client.images.generate(
                model=model_config.name,
                prompt=prompt,
                size=size or model_config.size,
                quality=quality or model_config.quality,
                n=1
            )
            
            # 获取生成的图像URL
            image_url = response.data[0].url if response.data else None
            
            # 记录API响应结果
            mlflow.log_metric("api_call_success", 1.0)
            mlflow.log_metric("response_data_count", len(response.data) if response.data else 0)
            
            if image_url:
                # 安全地记录URL信息（避免过长）
                mlflow.set_tag("image_generated", "true")
                mlflow.set_tag("url_domain", image_url.split('/')[2] if '/' in image_url else "unknown")
            else:
                mlflow.set_tag("image_generated", "false")
            
            return image_url
            
        except Exception as e:
            # 记录API调用错误
            mlflow.set_tag("api_error", str(e)[:200])  # 限制错误信息长度
            mlflow.log_metric("api_call_success", 0.0)
            raise e 