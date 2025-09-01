"""
AI内容生成器模块
"""

from .outline_generator import OutlineGenerator
from .slide_generator import SlideGenerator
from .image_generator import ImageGenerator
from .title_generator import TitleGenerator

# 导出提供商相关类
from app.core.factory import ImageProviderFactory
from app.core.base import BaseImageProvider, ImageGenerationResult

# 导入提供商模块以触发注册
from . import providers

__all__ = [
    "OutlineGenerator",
    "SlideGenerator", 
    "ImageGenerator",
    "TitleGenerator",
    "ImageProviderFactory",
    "BaseImageProvider", 
    "ImageGenerationResult"
] 