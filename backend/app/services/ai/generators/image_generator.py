"""
图片生成器
"""

from typing import Optional
from app.core.logging import get_logger
from .base_generator import BaseGenerator

logger = get_logger(__name__)


class ImageGenerator(BaseGenerator):
    """图片生成器"""
    
    async def generate_image(
        self,
        image_prompt: str,
        model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None
    ) -> Optional[str]:
        """生成图片"""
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
            logger.warning(
                message="没有可用的图像生成模型配置",
                operation="image_generation_no_model"
            )
            return None
        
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
        
        try:
            # 调用图像生成API
            image_url = await self._call_image_api(model_config, enhanced_prompt, quality, size)
            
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
    
    async def _call_image_api(self, model_config, prompt: str, quality: Optional[str] = None, size: Optional[str] = None) -> Optional[str]:
        """调用图像生成API，包含MLflow追踪"""
        # 确保MLflow已初始化
        if self.mlflow_tracker.is_initialized:
            # 安全地开始一个嵌套的MLflow运行用于这次图像生成调用
            run_name = f"{model_config.name}_ImageGeneration"
            run = self.mlflow_tracker.start_nested_run(run_name=run_name)
            
            try:
                # 只有在成功启动运行时才记录参数
                if run:
                    # 记录调用参数
                    self.mlflow_tracker.log_params({
                        "model_name": model_config.name,
                        "model_provider": model_config.provider,
                        "prompt_length": len(prompt),
                        "generator_class": self.__class__.__name__,
                        "image_size": model_config.size,
                        "quality": model_config.quality
                    })
                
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
                
                # 只有在成功启动运行时才记录指标
                if run:
                    # 记录响应指标
                    self.mlflow_tracker.log_metrics({
                        "success": 1.0 if image_url else 0.0,
                        "response_data_count": len(response.data) if response.data else 0,
                        "prompt_chars": len(prompt)
                    })
                
                return image_url
                
            finally:
                # 只有在成功启动运行时才结束运行
                if run:
                    self.mlflow_tracker.end_run()
        else:
            # 如果MLflow未初始化，直接调用API
            logger.warning(
                message="MLflow未初始化，图像生成调用将不被追踪",
                extra_data={"model_name": model_config.name},
                operation="image_call_no_tracking"
            )
            client = model_config.get_client()
            response = await client.images.generate(
                model=model_config.name,
                prompt=prompt,
                size=size or model_config.size,
                quality=quality or model_config.quality,
                n=1
            )
            return response.data[0].url if response.data else None 