"""
通义千问图片生成适配器
支持阿里云通义千问文生图API - SDK实现
"""

import logging
import time
from typing import Optional, List, Dict, Any
import dashscope
from dashscope import MultiModalConversation
from app.core.base import BaseImageProvider, ImageGenerationResult

logger = logging.getLogger(__name__)


class QwenImageProvider(BaseImageProvider):
    """通义千问(Qwen)图片生成适配器"""
    
    # 常量定义
    DEFAULT_SIZE = "1328*1328"
    
    # 尺寸映射 - 通义千问支持的尺寸
    SIZE_MAPPING = {
        "256x256": "1664*928",
        "512x512": "1472*1140", 
        "1024x1024": "1328*1328",
        "1024x1792": "1140*1472",
        "1792x1024": "928*1664"
    }

    def __init__(self, model_config):
        super().__init__(model_config)
        self.api_key = getattr(model_config, 'api_key', '')
        
        # 配置dashscope SDK
        if self.api_key:
            dashscope.api_key = self.api_key

    async def generate_image(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """生成图片 - 通义千问SDK实现"""
        try:
            if not self.api_key:
                error_msg = "通义千问API密钥未配置"
                logger.error(error_msg)
                return ImageGenerationResult(
                    success=False,
                    error_message=error_msg
                )

            # 准备API参数
            final_size = self._convert_size(size)
            
            logger.info(
                "调用通义千问图片生成SDK: model=%s, size=%s",
                self.model_config.name, final_size
            )

            # 调用通义千问SDK
            response = MultiModalConversation.call(
                model=self.model_config.name,
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": prompt}]
                    }
                ],
                result_format='message',
                stream=False,
                watermark=kwargs.get('watermark', False),
                prompt_extend=kwargs.get('prompt_extend', True),
                negative_prompt=kwargs.get('negative_prompt', ''),
                size=final_size
            )

            # 处理响应
            response_handler = QwenResponseHandler()
            image_url = response_handler.extract_image_url(response)
            
            if image_url:
                logger.info("通义千问图片生成成功: %s...", image_url[:50])
                
                metadata = response_handler.extract_metadata(response, {
                    'model': self.model_config.name,
                    'size': final_size,
                    'quality': quality
                })
                
                return ImageGenerationResult(
                    success=True,
                    image_url=image_url,
                    metadata=metadata
                )
            
            error_msg = f"通义千问API返回空数据: {response}"
            logger.warning(error_msg)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )

        except Exception as e:
            error_msg = f"通义千问图片生成失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )

    def _convert_size(self, size: Optional[str]) -> str:
        """转换尺寸格式为通义千问支持的格式"""
        if not size:
            return self.DEFAULT_SIZE
        
        # 如果已经是通义千问格式，直接返回
        if '*' in size:
            return size
        
        # 转换OpenAI格式到通义千问格式
        return self.SIZE_MAPPING.get(size, self.DEFAULT_SIZE)

    def supports_model(self, model_name: str) -> bool:
        """检查是否支持通义千问模型"""
        return model_name.startswith(('qwen-', 'tongyi-'))

    def get_supported_models(self) -> List[str]:
        """获取支持的通义千问模型列表"""
        return ['qwen-image', 'qwen-image-vl', 'tongyi-image']

    def validate_config(self) -> bool:
        """验证配置是否完整"""
        required_fields = ['api_key', 'name']
        for field in required_fields:
            if not hasattr(self.model_config, field) or not getattr(self.model_config, field):
                return False
        return True


class QwenResponseHandler:
    """通义千问响应处理器"""
    
    def extract_image_url(self, response: Dict[str, Any]) -> Optional[str]:
        """提取通义千问SDK格式的图片URL"""
        # SDK响应格式: output.choices[0].message.content[0].image
        if (response.get('output') and 
            response['output'].get('choices') and 
            len(response['output']['choices']) > 0 and
            response['output']['choices'][0].get('message') and
            response['output']['choices'][0]['message'].get('content') and
            len(response['output']['choices'][0]['message']['content']) > 0):
            
            content = response['output']['choices'][0]['message']['content'][0]
            if content.get('image'):
                return content['image']
        
        return None
    
    def extract_metadata(self, response: Dict[str, Any], api_params: Dict[str, Any]) -> Dict[str, Any]:
        """提取通义千问SDK格式的元数据"""
        metadata = {
            'size': api_params.get('size'),
            'model': api_params.get('model'),
            'created': int(time.time())
        }
        
        # 添加通义千问特定的元数据
        if response.get('request_id'):
            metadata['request_id'] = response['request_id']
        if response.get('usage'):
            metadata['usage'] = response['usage']
            
        return metadata