"""
图片生成提供商模块
"""

from app.core.base import BaseImageProvider, ImageGenerationResult
from app.core.factory import ImageProviderFactory
from .openai_compatible import OpenAICompatibleImageProvider
from .qwen import QwenImageProvider
from .volcengine_ark import VolcengineArkImageProvider
from .openrouter_gemini import OpenRouterGeminiImageProvider

# 注册提供商
ImageProviderFactory.register_provider("openai", OpenAICompatibleImageProvider)
ImageProviderFactory.register_provider("qwen", QwenImageProvider)
ImageProviderFactory.register_provider("volcengine_ark", VolcengineArkImageProvider)
ImageProviderFactory.register_provider("openrouter_gemini", OpenRouterGeminiImageProvider)

__all__ = [
    "BaseImageProvider",
    "ImageGenerationResult", 
    "ImageProviderFactory",
    "OpenAICompatibleImageProvider",
    "QwenImageProvider",
    "VolcengineArkImageProvider",
    "OpenRouterGeminiImageProvider"
]