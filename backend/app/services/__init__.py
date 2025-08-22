"""
Service模块
统一导入所有Service类 - 重构版本
"""

# 基础服务
from .user import UserService
from .document import BaseDocumentService
from .presentation import PresentationService
from .favorite import FavoriteDocumentService
# 旧的 GenerationService 已移除，统一改用按领域服务

# 图片服务模块
from .image import GeneratedImageService, ImageStorageService, image_storage_service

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
    
    # AI生成Service（按领域提供，无统一旧入口）
    
    # 图片Service（重构后的模块化服务）
    "GeneratedImageService",
    "ImageStorageService", 
    "image_storage_service",
    
    # 主题Service（重构后的模块化服务）
    "CustomThemeService",
    "ThemeConfigService",
    "theme_config_service",
] 