"""
图片生成提供商基类
定义所有图片生成提供商的统一接口
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class ImageGenerationResult:
    """图片生成结果"""
    success: bool
    image_url: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class BaseImageProvider(ABC):
    """图片生成提供商基类"""
    
    def __init__(self, model_config):
        self.model_config = model_config
    
    @abstractmethod
    async def generate_image(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """
        生成图片
        
        Args:
            prompt: 图片描述提示词
            size: 图片尺寸，如 "1024x1024"
            quality: 图片质量，如 "standard" 或 "hd"
            **kwargs: 其他提供商特定参数
            
        Returns:
            ImageGenerationResult: 生成结果
        """
        pass
    
    @abstractmethod
    def supports_model(self, model_name: str) -> bool:
        """
        检查是否支持指定模型
        
        Args:
            model_name: 模型名称
            
        Returns:
            bool: 是否支持该模型
        """
        pass
    
    @abstractmethod
    def get_supported_models(self) -> List[str]:
        """
        获取支持的模型列表
        
        Returns:
            List[str]: 支持的模型名称列表
        """
        pass
    
    def get_provider_name(self) -> str:
        """
        获取提供商名称
        
        Returns:
            str: 提供商名称
        """
        return self.__class__.__name__.replace('ImageProvider', '').lower()