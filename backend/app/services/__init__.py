"""
Service模块
统一导入所有Service类 - 重构版本
"""

# 基础服务
from .user.service import UserService
from .document.service import BaseDocumentService
from .presentation import PresentationService
from .favorite import FavoriteDocumentService
from .generation.service import GenerationService

# 图片服务模块
from .image import BaseImageService, ImageGenerationService, ImageUploadService, ImageSearchService

# 主题服务模块  
from .theme import CustomThemeService, ThemeConfigService, theme_config_service

__all__ = [
    # 用户Service
    "UserService",
    
    # 文档Service（统一命名为document）
    "BaseDocumentService",
    
    # 演示文稿Service
    "PresentationService",
    
    # 收藏Service
    "FavoriteDocumentService",
    
    # AI生成Service
    "GenerationService",
    
    # 图片Service（重构后的模块化服务）
    "BaseImageService",
    "ImageGenerationService", 
    "ImageUploadService",
    "ImageSearchService",
    
    # 主题Service（重构后的模块化服务）
    "CustomThemeService",
    "ThemeConfigService",
    "theme_config_service",
] 