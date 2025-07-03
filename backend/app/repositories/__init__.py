"""
Repository模块
统一导入所有Repository类
"""

# Repository包
# 统一命名规范：与前端Prisma模型保持一致

from .base import BaseRepository
from .user import UserRepository
from .document import BaseDocumentRepository
from .presentation import PresentationRepository
from .theme import CustomThemeRepository
from .favorite import FavoriteDocumentRepository
from .image import GeneratedImageRepository

__all__ = [
    # 基础Repository
    "BaseRepository",
    
    # 用户Repository
    "UserRepository",
    
    # 文档Repository（统一命名为document）
    "BaseDocumentRepository",
    
    # 演示文稿Repository
    "PresentationRepository",
    
    # 主题Repository（统一命名为theme）
    "CustomThemeRepository",
    
    # 收藏Repository
    "FavoriteDocumentRepository",
    
    # 图片Repository（统一命名为image）
    "GeneratedImageRepository",
] 