"""
图片生成提供商模块
"""

from app.core.base import BaseImageProvider, ImageGenerationResult
from app.core.factory import ImageProviderFactory
from .openai_compatible import OpenAICompatibleImageProvider
from .qwen import QwenImageProvider
from .volcengine_ark import VolcengineArkImageProvider

# 注册提供商
ImageProviderFactory.register_provider("openai", OpenAICompatibleImageProvider)
ImageProviderFactory.register_provider("qwen", QwenImageProvider)
ImageProviderFactory.register_provider("volcengine_ark", VolcengineArkImageProvider)

__all__ = [
    "BaseImageProvider",
    "ImageGenerationResult", 
    "ImageProviderFactory",
    "OpenAICompatibleImageProvider",
    "QwenImageProvider",
    "VolcengineArkImageProvider"
]