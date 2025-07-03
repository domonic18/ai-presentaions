"""
数据模型模块
统一导入所有数据模型
"""

# 数据模型包
# 统一命名规范：与前端Prisma模型保持一致

from .user import User
from .document import BaseDocument, DocumentType
from .presentation import Presentation
from .theme import CustomTheme
from .favorite import FavoriteDocument
from .image import GeneratedImage

__all__ = [
    # 用户模型
    "User",
    
    # 文档相关模型（统一命名为document）
    "BaseDocument",
    "DocumentType",
    
    # 演示文稿模型
    "Presentation",
    
    # 主题模型（统一命名为theme）
    "CustomTheme",
    
    # 收藏模型
    "FavoriteDocument",
    
    # 图片模型（统一命名为image）
    "GeneratedImage",
] 