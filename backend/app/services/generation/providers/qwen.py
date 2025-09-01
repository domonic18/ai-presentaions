"""
通义千问图片生成适配器
支持阿里云通义千问文生图API
"""

import logging
import json
import time
from typing import Optional, List, Dict, Any
import httpx
from app.core.base import BaseImageProvider, ImageGenerationResult

logger = logging.getLogger(__name__)


class QwenImageProvider(BaseImageProvider):
    """通义千问(Qwen)图片生成适配器"""
    
    # 常量定义
    DEFAULT_BASE_URL = "https://dashscope.aliyuncs.com"
    DEFAULT_SIZE = "1328*1328"
    API_ENDPOINT = "/api/v1/services/aigc/multimodal-generation/generation"
    
    # 尺寸映射
    SIZE_MAPPING = {
        "256x256": "256*256",
        "512x512": "512*512", 
        "1024x1024": "1024*1024",
        "1024x1792": "1024*1792",
        "1792x1024": "1792*1024"
    }

    def __init__(self, model_config):
        super().__init__(model_config)
        self.base_url = getattr(model_config, 'base_url', self.DEFAULT_BASE_URL)
        self.api_key = getattr(model_config, 'api_key', '')

    async def generate_image(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """生成图片 - 通义千问实现"""
        try:
            if not self.api_key:
                error_msg = "通义千问API密钥未配置"
                logger.error(error_msg)
                return ImageGenerationResult(
                    success=False,
                    error_message=error_msg
                )

            # 准备API参数
            api_params = self._prepare_api_params(prompt, size, quality, kwargs)

            logger.info(
                "调用通义千问图片生成API: model=%s, size=%s",
                api_params['model'], api_params['parameters']['size']
            )

            # 调用通义千问API
            response = await self._call_api(api_params)

            # 处理响应
            response_handler = QwenResponseHandler()
            image_url = response_handler.extract_image_url(response)
            
            if image_url:
                logger.info("通义千问图片生成成功: %s...", image_url[:50])
                
                metadata = response_handler.extract_metadata(response, api_params)
                
                return ImageGenerationResult(
                    success=True,
                    image_url=image_url,
                    metadata=metadata
                )
            
            error_msg = "通义千问API返回空数据"
            logger.warning(error_msg)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )

        except httpx.RequestError as e:
            error_msg = f"通义千问请求错误: {str(e)}"
            logger.error(error_msg)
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

    def _prepare_api_params(self, prompt: str, size: Optional[str], 
                           quality: Optional[str], kwargs: Dict[str, Any]) -> Dict[str, Any]:
        """准备API请求参数"""
        # 转换尺寸格式
        qwen_size = self._convert_size(size)
        
        # 构建请求参数
        params = {
            "model": self.model_config.name,
            "input": {
                "messages": [
                    {
                        "role": "user",
                        "content": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ]
            },
            "parameters": {
                "size": qwen_size,
                "n": 1,
                "prompt_extend": True,
                "watermark": False
            }
        }

        # 处理可选参数
        if 'negative_prompt' in kwargs:
            params['parameters']['negative_prompt'] = kwargs['negative_prompt']
        
        if 'prompt_extend' in kwargs:
            params['parameters']['prompt_extend'] = bool(kwargs['prompt_extend'])
        
        if 'watermark' in kwargs:
            params['parameters']['watermark'] = bool(kwargs['watermark'])

        return params

    def _convert_size(self, size: Optional[str]) -> str:
        """转换尺寸格式为通义千问支持的格式"""
        if not size:
            return self.DEFAULT_SIZE
        
        # 如果已经是通义千问格式，直接返回
        if '*' in size:
            return size
        
        # 转换OpenAI格式到通义千问格式
        return self.SIZE_MAPPING.get(size, self.DEFAULT_SIZE)

    async def _call_api(self, api_params: Dict[str, Any]) -> Dict[str, Any]:
        """调用通义千问API"""
        url = f"{self.base_url}{self.API_ENDPOINT}"
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, headers=headers, json=api_params)
            response.raise_for_status()
            return response.json()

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
        """提取通义千问格式的图片URL"""
        if (response.get('output') and 
            response['output'].get('task_status') == 'SUCCEEDED' and
            response['output'].get('results') and 
            len(response['output']['results']) > 0):
            
            result = response['output']['results'][0]
            if result.get('output_image'):
                return result['output_image']
            elif result.get('url'):
                return result['url']
        
        return None
    
    def extract_metadata(self, response: Dict[str, Any], api_params: Dict[str, Any]) -> Dict[str, Any]:
        """提取通义千问格式的元数据"""
        metadata = {
            'size': api_params.get('parameters', {}).get('size'),
            'model': api_params.get('model'),
            'created': int(time.time())
        }
        
        # 添加通义千问特定的元数据
        if response.get('output') and response['output'].get('task_id'):
            metadata['task_id'] = response['output']['task_id']
        if response.get('usage'):
            metadata['usage'] = response['usage']
            
        return metadata