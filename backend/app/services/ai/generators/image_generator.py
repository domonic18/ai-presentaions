"""
图片生成器 - 使用MLflow Tracing进行观察性
"""

import mlflow
import time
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
    
    async def generate_image(
        self,
        image_prompt: str,
        model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None
    ) -> Optional[str]:
        """生成图片 - 使用MLflow Tracing记录整个过程"""
        
        # 创建唯一的运行标识符，避免并发冲突
        timestamp = int(time.time() * 1000)  # 毫秒级时间戳
        run_suffix = f"_{timestamp}_{id(self)}"
        
        # 使用动态名称的trace装饰器
        @mlflow.trace(name=f"generate_image{run_suffix}", span_type="CHAIN")
        async def _generate_image_traced():
            # 记录输入参数 - 使用唯一的键名
            mlflow.set_tag("operation", "image_generation")
            mlflow.set_tag("requested_model", model_name or "default")
            mlflow.set_tag("timestamp", str(timestamp))
            
            # 使用带时间戳的参数键，避免冲突
            mlflow.log_param(f"original_prompt_{timestamp}", image_prompt)
            mlflow.log_param(f"theme_prompt_{timestamp}", theme_prompt or "professional business presentation")
            mlflow.log_param(f"quality_{timestamp}", quality or "standard")
            mlflow.log_param(f"size_{timestamp}", size or "1024x1024")
            
            logger.ai_operation(
                operation="开始生成图片",
                model_name=model_name,
                details={
                    "prompt_length": len(image_prompt),
                    "prompt_preview": image_prompt[:100],
                    "timestamp": timestamp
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
                enhanced_prompt = await self._enhance_prompt(image_prompt, theme_prompt, timestamp)
                
                # 调用图像生成API
                image_url = await self._call_image_api(model_config, enhanced_prompt, quality, size, timestamp)
                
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
                        "generated_url": image_url[:100] if image_url else None,
                        "timestamp": timestamp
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
                        "prompt": image_prompt[:100],
                        "timestamp": timestamp
                    },
                    operation="image_generation_failed",
                    exception=e
                )
                return None
        
        # 执行带追踪的生成函数
        return await _generate_image_traced()
    
    async def _enhance_prompt(self, image_prompt: str, theme_prompt: Optional[str], timestamp: int) -> str:
        """优化图片提示词"""
        
        @mlflow.trace(name=f"enhance_prompt_{timestamp}", span_type="TRANSFORMATION")
        async def _enhance_prompt_traced():
            # 记录输入 - 使用唯一键名
            mlflow.log_param(f"original_prompt_length_{timestamp}", len(image_prompt))
            mlflow.log_param(f"theme_{timestamp}", theme_prompt or "professional business presentation")
            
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
            mlflow.log_param(f"enhanced_prompt_length_{timestamp}", len(enhanced_prompt))
            mlflow.set_tag("enhancement_applied", "true")
            
            return enhanced_prompt
        
        return await _enhance_prompt_traced()
    
    async def _call_image_api(
        self, 
        model_config, 
        prompt: str, 
        quality: Optional[str] = None, 
        size: Optional[str] = None,
        timestamp: int = None
    ) -> Optional[str]:
        """调用图像生成API - 纯MLflow Tracing实现"""
        
        if timestamp is None:
            timestamp = int(time.time() * 1000)
        
        @mlflow.trace(name=f"call_image_api_{timestamp}", span_type="LLM")
        async def _call_image_api_traced():
            # 记录API调用参数 - 使用唯一键名
            mlflow.set_tag("model_name", model_config.name)
            mlflow.set_tag("model_provider", model_config.provider)
            mlflow.log_param(f"final_prompt_{timestamp}", prompt[:200])  # 只记录前200字符
            mlflow.log_param(f"prompt_length_{timestamp}", len(prompt))
            mlflow.log_param(f"image_size_{timestamp}", size or model_config.size)
            mlflow.log_param(f"quality_{timestamp}", quality or model_config.quality)
            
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
        
        return await _call_image_api_traced() 