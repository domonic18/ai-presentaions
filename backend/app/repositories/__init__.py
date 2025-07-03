"""
Repository模块
统一导入所有Repository类
"""

# 基础Repository
from .base import BaseRepository

# 用户Repository
from .user import UserRepository

# 基础文档Repository
from .base_document import BaseDocumentRepository

# 演示文稿Repository
from .presentation import PresentationRepository

# 自定义主题Repository
from .custom_theme import CustomThemeRepository

# 收藏功能Repository
from .favorite import FavoriteRepository

# 生成图片Repository
from .generated_image import GeneratedImageRepository


__all__ = [
    "BaseRepository",
    "UserRepository", 
    "BaseDocumentRepository",
    "PresentationRepository",
    "CustomThemeRepository",
    "FavoriteRepository",
    "GeneratedImageRepository"
] 