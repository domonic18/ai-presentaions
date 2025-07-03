"""
Service模块
统一导入所有Service类
"""

# 基础文档Service
from .base_document import BaseDocumentService

# 演示文稿Service
from .presentation import PresentationService

# 自定义主题Service
from .custom_theme import CustomThemeService

# 收藏功能Service
from .favorite import FavoriteService

# 生成图片Service
from .generated_image import GeneratedImageService

# AI生成Service (保留原有的)
from .generation import GenerationService

# 用户Service
from .user import UserService


__all__ = [
    "BaseDocumentService",
    "PresentationService", 
    "CustomThemeService", 
    "FavoriteService",
    "GeneratedImageService",
    "GenerationService",
    "UserService"
] 