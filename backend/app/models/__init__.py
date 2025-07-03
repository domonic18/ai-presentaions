"""
数据模型模块
统一导入所有数据模型
"""

# 用户模型
from .user import User

# 基础文档模型
from .base_document import BaseDocument, DocumentType

# 演示文稿模型
from .presentation import Presentation

# 自定义主题模型
from .custom_theme import CustomTheme

# 收藏功能模型
from .favorite import FavoriteDocument

# 生成图片模型
from .generated_image import GeneratedImage


__all__ = [
    "User",
    "BaseDocument", 
    "DocumentType",
    "Presentation",
    "CustomTheme",
    "FavoriteDocument", 
    "GeneratedImage"
] 