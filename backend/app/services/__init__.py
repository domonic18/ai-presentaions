"""
Service模块
统一导入所有Service类
"""

# Service包
# 统一命名规范：与前端Prisma模型保持一致

from .user import UserService
from .document import BaseDocumentService
from .presentation import PresentationService
from .theme import CustomThemeService
from .favorite import FavoriteDocumentService
from .image import GeneratedImageService
from .generation import GenerationService

__all__ = [
    # 用户Service
    "UserService",
    
    # 文档Service（统一命名为document）
    "BaseDocumentService",
    
    # 演示文稿Service
    "PresentationService",
    
    # 主题Service（统一命名为theme）
    "CustomThemeService",
    
    # 收藏Service
    "FavoriteDocumentService",
    
    # 图片Service（统一命名为image）
    "GeneratedImageService",
    
    # AI生成Service
    "GenerationService",
] 