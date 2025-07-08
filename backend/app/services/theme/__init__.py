"""
主题服务模块
统一管理主题配置、自定义主题等功能
"""

from .service import CustomThemeService
from .config_service import ThemeConfigService

# 创建全局实例
theme_config_service = ThemeConfigService()

__all__ = [
    "CustomThemeService",
    "ThemeConfigService",
    "theme_config_service"
] 