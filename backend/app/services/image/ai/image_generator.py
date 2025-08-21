"""
图片生成器（领域：image） - 使用MLflow Tracing进行观察性
"""

import mlflow
from typing import Optional, Any
from app.core.logging import get_logger
from app.services.common import BaseAIClient, ModelConfig
from mlflow.entities import SpanType

logger = get_logger(__name__)


class ImageGenerator(BaseAIClient):
    """图片生成器 - 使用MLflow追踪"""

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
        **kwargs: Any,
    ) -> Optional[str]:
        mlflow.set_tag("operation", "image_generation")
        mlflow.set_tag("requested_model", model_name or "default")

        if width and height and not size:
            size = f"{width}x{height}"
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
                "style": style,
            },
        )

        model_config = None
        if model_name:
            model_config = BaseAIClient.get_image_model_by_name(self, model_name=model_name)
        else:
            model_config = self.default_image_model

        if not model_config:
            mlflow.set_tag("error", "no_model_config")
            logger.warning(message="没有可用的图像生成模型配置", operation="image_generation_no_model")
            return None

        mlflow.set_tag("actual_model", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        mlflow.set_tag("final_size", size or model_config.size)
        mlflow.set_tag("final_quality", quality or model_config.quality)

        try:
            enhanced_prompt = await self._enhance_prompt(image_prompt, theme_prompt)
            image_url = await self._call_image_api(model_config, enhanced_prompt, quality, size)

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
                    "final_quality": quality or model_config.quality,
                },
            )

            return image_url
        except Exception as e:
            mlflow.set_tag("error", str(e))
            mlflow.set_tag("success", "false")
            logger.error(
                message="图片生成失败",
                extra_data={
                    "error": str(e),
                    "model_name": model_config.name if model_config else None,
                    "prompt": image_prompt[:100],
                    "size": size,
                    "quality": quality,
                },
                operation="image_generation_failed",
                exception=e,
            )
            return None

    @mlflow.trace(span_type=SpanType.PARSER)
    async def _enhance_prompt(self, image_prompt: str, theme_prompt: Optional[str]) -> str:
        mlflow.set_tag("original_prompt_length", len(image_prompt))
        mlflow.set_tag("theme", theme_prompt or "professional business presentation")
        enhanced_prompt = self.prompt_manager.render_user_prompt(
            "image",
            "image_generation",
            image_prompt=image_prompt,
            theme_prompt=theme_prompt or "professional business presentation",
        )
        mlflow.set_tag("enhanced_prompt_length", len(enhanced_prompt))
        mlflow.set_tag("enhancement_applied", "true")
        return enhanced_prompt

    @mlflow.trace(span_type=SpanType.LLM)
    async def _call_image_api(
        self,
        model_config: ModelConfig,
        prompt: str,
        quality: Optional[str] = None,
        size: Optional[str] = None,
    ) -> Optional[str]:
        mlflow.set_tag("model_name", model_config.name)
        mlflow.set_tag("model_provider", model_config.provider)
        mlflow.set_tag("prompt_length", len(prompt))
        mlflow.set_tag("image_size", size or model_config.size)
        mlflow.set_tag("quality", quality or model_config.quality)
        try:
            client = model_config.get_client()
            response = await client.images.generate(
                model=model_config.name,
                prompt=prompt,
                size=size or model_config.size,
                quality=quality or model_config.quality,
                n=1,
            )
            image_url = response.data[0].url if response.data else None
            mlflow.set_tag("api_call_success", "true")
            mlflow.set_tag("response_data_count", len(response.data) if response.data else 0)
            if image_url:
                mlflow.set_tag("image_generated", "true")
                mlflow.set_tag("url_domain", image_url.split("/")[2] if "/" in image_url else "unknown")
            else:
                mlflow.set_tag("image_generated", "false")
            return image_url
        except Exception as e:
            mlflow.set_tag("api_error", str(e)[:200])
            mlflow.set_tag("api_call_success", "false")
            raise e

