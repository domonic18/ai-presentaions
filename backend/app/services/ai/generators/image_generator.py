"""
图片生成器 - 使用MLflow Tracing进行观察性
"""

import mlflow
from typing import Optional, Any
from app.core.logging import get_logger
from app.services.common import BaseAIClient, ModelConfig
from mlflow.entities import SpanType

logger = get_logger(__name__)

# 注意：不要在模块导入时全局启用 autolog，以免在 MLflow 不可用时阻塞启动。
# autolog 的启用由 BaseAIClient -> MLflowTracker 在初始化成功后统一处理。


class ImageGenerator(BaseAIClient):
    """图片生成器 - 使用MLflow官方推荐的追踪方式"""
    
    # 声明类属性，避免 linter 错误
    prompt_manager = None
    default_image_model = None
    
    def __init__(self):
        super().__init__()
        from app.prompts import get_prompt_manager
        self.prompt_manager = get_prompt_manager()
    
    @mlflow.trace(span_type=SpanType.CHAIN)
    async def generate_image(
        self,
        image_prompt: str,
        model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None,
        width: Optional[int] = None,
        height: Optional[int] = None,
        style: Optional[str] = None,
        **kwargs: Any  # 接受其他可能的参数
    ) -> Optional[str]:
        """生成图片 - 使用MLflow官方推荐的追踪方式"""
        
        # 记录输入参数
        mlflow.set_tag("operation", "image_generation")
        mlflow.set_tag("requested_model", model_name or "default")
        
        # 处理尺寸参数：如果提供了width和height，转换为size格式
        if width and height and not size:
            size = f"{width}x{height}"
        
        # 处理风格参数：如果提供了style但没有quality，使用style作为quality
        if style and not quality:
            quality = style
        
        logger.ai_operation(
            operation="开始生成图片",
            model_name=model_name,
            details={
                "prompt_length": len(image_prompt),
                "prompt_preview": image_prompt[:100],
                "size": size,
                "quality": quality,
                "style": style
            }
        )
        
        # 获取模型配置
        model_config = None
        if model_name:
            # 显式传递参数名称，避免 linter 错误
            model_config = BaseAIClient.get_image_model_by_name(self, model_name=model_name)
        else:
            model_config = self.default_image_model
        
        if not model_config:
            mlflow.set_tag("error", "no_model_config")
            logger.warning(
                message="没有可用的图像生成模型配置",
                operation="image_generation_no_model"
            )
            return None
        
        # 记录实际使用的模型和参数
        mlflow.set_tag("actual_model", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        mlflow.set_tag("final_size", size or model_config.size)
        mlflow.set_tag("final_quality", quality or model_config.quality)
        
        try:
            # 优化提示词
            enhanced_prompt = await self._enhance_prompt(image_prompt, theme_prompt)
            
            # 调用图像生成API - MLflow会自动追踪OpenAI API调用
            image_url = await self._call_image_api(model_config, enhanced_prompt, quality, size)
            
            # 记录成功结果
            mlflow.set_tag("success", "true")
            if image_url:
                mlflow.set_tag("result_url_prefix", image_url[:50])
            
            logger.ai_operation(
                operation="图片生成成功",
                model_name=model_config.name,
                details={
                    "original_prompt": image_prompt,
                    "enhanced_prompt_length": len(enhanced_prompt),
                    "generated_url": image_url[:100] if image_url else None,
                    "final_size": size or model_config.size,
                    "final_quality": quality or model_config.quality
                }
            )
            
            return image_url
            
        except Exception as e:
            # 记录错误
            mlflow.set_tag("error", str(e))
            mlflow.set_tag("success", "false")
            
            logger.error(
                message="图片生成失败",
                extra_data={
                    "error": str(e),
                    "model_name": model_config.name,
                    "prompt": image_prompt[:100],
                    "size": size,
                    "quality": quality
                },
                operation="image_generation_failed",
                exception=e
            )
            return None
    
    @mlflow.trace(span_type=SpanType.PARSER)
    async def _enhance_prompt(self, image_prompt: str, theme_prompt: Optional[str]) -> str:
        """优化图片提示词"""
        
        # 记录输入
        mlflow.set_tag("original_prompt_length", len(image_prompt))
        mlflow.set_tag("theme", theme_prompt or "professional business presentation")
        
        # 使用prompt管理器优化图片提示词
        enhanced_prompt = self.prompt_manager.render_user_prompt(
            "image", "image_generation",
            image_prompt=image_prompt,
            theme_prompt=theme_prompt or "professional business presentation"
        )
        
        # 记录输出
        mlflow.set_tag("enhanced_prompt_length", len(enhanced_prompt))
        mlflow.set_tag("enhancement_applied", "true")
        
        return enhanced_prompt
    
    @mlflow.trace(span_type=SpanType.LLM)
    async def _call_image_api(
        self, 
        model_config: ModelConfig, 
        prompt: str, 
        quality: Optional[str] = None, 
        size: Optional[str] = None
    ) -> Optional[str]:
        """调用图像生成API - MLflow会自动追踪OpenAI调用"""
        
        # 记录API调用参数
        mlflow.set_tag("model_name", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        mlflow.set_tag("prompt_length", len(prompt))
        mlflow.set_tag("image_size", size or model_config.size)
        mlflow.set_tag("quality", quality or model_config.quality)
        
        try:
            # 调用图像生成API - MLflow会自动追踪这个调用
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
            mlflow.set_tag("api_call_success", "true")
            mlflow.set_tag("response_data_count", len(response.data) if response.data else 0)
            
            if image_url:
                mlflow.set_tag("image_generated", "true")
                mlflow.set_tag("url_domain", image_url.split('/')[2] if '/' in image_url else "unknown")
            else:
                mlflow.set_tag("image_generated", "false")
            
            return image_url
            
        except Exception as e:
            # 记录API调用错误
            mlflow.set_tag("api_error", str(e)[:200])
            mlflow.set_tag("api_call_success", "false")
            raise e 