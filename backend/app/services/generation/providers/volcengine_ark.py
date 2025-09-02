"""
火山引擎方舟(Volcengine Ark)图片生成适配器
支持火山引擎方舟文生图API - SDK实现
"""

import logging
import time
from typing import Optional, List, Dict, Any
import os
from volcenginesdkarkruntime import Ark
from app.core.base import BaseImageProvider, ImageGenerationResult

logger = logging.getLogger(__name__)


class VolcengineArkImageProvider(BaseImageProvider):
    """火山引擎方舟(Volcengine Ark)图片生成适配器"""
    
    # 常量定义
    DEFAULT_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
    DEFAULT_TIMEOUT = 60
    DEFAULT_SIZE = "1024x1024"
    DEFAULT_QUALITY = "standard"
    
    # 支持的模型列表
    SUPPORTED_MODELS = [
        "doubao-seedream-3-0-t2i-250415",
        "doubao-seedream-3-0-t2i",
        "doubao-seedream-2-0-t2i",
        "doubao-seedream-1-0-t2i"
    ]

    def __init__(self, model_config):
        super().__init__(model_config)
        self.client = self._create_client()

    def _create_client(self):
        """创建火山引擎方舟客户端"""
        if not hasattr(self.model_config, 'api_key') or not self.model_config.api_key:
            raise ValueError("火山引擎方舟API密钥未配置")
        
        base_url = getattr(self.model_config, 'base_url', self.DEFAULT_BASE_URL)
        
        # 清理base_url：去除前后空格
        if base_url:
            base_url = base_url.strip()
        
        # 确保base_url包含协议前缀
        if base_url and not base_url.startswith(('http://', 'https://')):
            # 如果没有协议前缀，默认使用https
            base_url = f"https://{base_url}"
            logger.warning("base_url缺少协议前缀，已自动添加https://")

        return Ark(
            api_key=self.model_config.api_key,
            base_url=base_url,
            timeout=getattr(self.model_config, 'timeout', self.DEFAULT_TIMEOUT)
        )

    async def generate_image(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """生成图片 - 火山引擎方舟SDK实现"""
        try:
            # 准备API参数 - 火山引擎方舟SDK不支持quality和n参数
            api_params = {
                'model': self.model_config.name,
                'prompt': prompt,
                'size': size or getattr(self.model_config, 'size', self.DEFAULT_SIZE)
            }

            # 添加其他可选参数
            if 'style' in kwargs:
                api_params['style'] = kwargs['style']
            if 'negative_prompt' in kwargs:
                api_params['negative_prompt'] = kwargs['negative_prompt']

            logger.info(
                "调用火山引擎方舟图片生成API: model=%s, size=%s",
                api_params['model'], api_params['size']
            )

            # 调用火山引擎方舟API
            response = self.client.images.generate(**api_params)

            # 处理响应
            response_handler = VolcengineArkResponseHandler()
            image_url = response_handler.extract_image_url(response)
            
            if image_url:
                logger.info("火山引擎方舟图片生成成功: %s...", image_url[:50])
                
                metadata = response_handler.extract_metadata(response, api_params, quality)
                
                return ImageGenerationResult(
                    success=True,
                    image_url=image_url,
                    metadata=metadata
                )
            
            error_msg = "火山引擎方舟API返回空数据"
            logger.warning(error_msg)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )

        except Exception as e:
            error_msg = f"火山引擎方舟图片生成失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )

    def supports_model(self, model_name: str) -> bool:
        """检查是否支持火山引擎方舟模型"""
        return model_name in self.SUPPORTED_MODELS or model_name.startswith(('doubao-', 'seedream-'))

    def get_supported_models(self) -> List[str]:
        """获取支持的火山引擎方舟模型列表"""
        return self.SUPPORTED_MODELS

    def validate_config(self) -> bool:
        """验证配置是否完整"""
        required_fields = ['api_key', 'name']
        for field in required_fields:
            if not hasattr(self.model_config, field) or not getattr(self.model_config, field):
                return False
        return True


class VolcengineArkResponseHandler:
    """火山引擎方舟响应处理器"""
    
    def extract_image_url(self, response: Any) -> Optional[str]:
        """提取火山引擎方舟格式的图片URL"""
        if response.data and len(response.data) > 0:
            return response.data[0].url
        return None
    
    def extract_metadata(self, response: Any, api_params: Dict[str, Any], quality: Optional[str] = None) -> Dict[str, Any]:
        """提取火山引擎方舟格式的元数据"""
        metadata = {
            'size': api_params.get('size'),
            'model': api_params.get('model'),
            'quality': quality,
            'created': int(time.time())
        }
        
        # 添加火山引擎方舟特定的元数据
        if hasattr(response, 'created') and response.created:
            metadata['created'] = response.created
        if hasattr(response, 'model') and response.model:
            metadata['model'] = response.model
            
        return metadata