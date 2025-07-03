"""
数据模型包初始化
"""

from .user import User
from .presentation import BaseDocument, Presentation, CustomTheme, FavoriteDocument, GeneratedImage

__all__ = [
    "User",
    "BaseDocument", 
    "Presentation",
    "CustomTheme",
    "FavoriteDocument", 
    "GeneratedImage"
] 