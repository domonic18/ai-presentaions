"""
主题配置服务 - 管理前端主题配置
从配置文件中加载主题信息，确保前后端主题配置一致
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional
from functools import lru_cache

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

class ThemeConfigService:
    """主题配置服务"""
    
    def __init__(self):
        # 主题配置文件路径
        # 从当前文件位置计算项目根目录
        project_root = Path(__file__).parent.parent.parent.parent
        self.themes_config_path = project_root / "config" / "themes.json"
        self._themes_cache = None
    
    @lru_cache(maxsize=1)
    def _load_themes_config(self) -> Dict[str, Any]:
        """加载主题配置文件"""
        try:
            if not self.themes_config_path.exists():
                logger.warning(f"主题配置文件不存在: {self.themes_config_path}")
                return self._get_default_config()
            
            with open(self.themes_config_path, 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger.info(f"成功加载主题配置，包含 {len(config.get('themes', {}))} 个主题")
                return config
                
        except Exception as e:
            logger.error(f"加载主题配置失败: {e}")
            return self._get_default_config()
    
    def get_theme_config(self, theme_name: str) -> Optional[Dict[str, Any]]:
        """获取指定主题的配置"""
        config = self._load_themes_config()
        themes = config.get('themes', {})
        
        if theme_name in themes:
            return themes[theme_name]
        
        logger.warning(f"未找到主题配置: {theme_name}")
        return None
    
    def get_presentation_style_config(self, style_name: str) -> Optional[Dict[str, Any]]:
        """获取指定演示风格的配置"""
        config = self._load_themes_config()
        styles = config.get('presentation_styles', {})
        
        if style_name in styles:
            return styles[style_name]
        
        logger.warning(f"未找到演示风格配置: {style_name}")
        return None
    
    def get_all_themes(self) -> Dict[str, Any]:
        """获取所有主题配置"""
        config = self._load_themes_config()
        return config.get('themes', {})
    
    def get_all_presentation_styles(self) -> Dict[str, Any]:
        """获取所有演示风格配置"""
        config = self._load_themes_config()
        return config.get('presentation_styles', {})
    
    def convert_theme_for_export(
        self, 
        theme_name: Optional[str] = None,
        presentation_style: Optional[str] = None,
        mode: str = "light"
    ) -> Dict[str, Any]:
        """
        将主题配置转换为导出器可用的格式
        
        Args:
            theme_name: 主题名称
            presentation_style: 演示风格
            mode: 模式 ('light' 或 'dark')
            
        Returns:
            导出器可用的主题配置
        """
        export_config = {
            "background_color": "FFFFFF",
            "primary_color": "000000",
            "secondary_color": "666666",
            "accent_color": "0066CC",
            "font_family": "Arial",
            "title_font_size": 32,
            "content_font_size": 18
        }
        
        # 应用主题配置
        if theme_name:
            theme_config = self.get_theme_config(theme_name)
            if theme_config:
                colors = theme_config.get('colors', {}).get(mode, {})
                fonts = theme_config.get('fonts', {})
                
                # 转换颜色格式（去掉 # 前缀）
                if 'background' in colors:
                    export_config['background_color'] = colors['background'].replace('#', '')
                if 'primary' in colors:
                    export_config['primary_color'] = colors['primary'].replace('#', '')
                if 'secondary' in colors:
                    export_config['secondary_color'] = colors['secondary'].replace('#', '')
                if 'accent' in colors:
                    export_config['accent_color'] = colors['accent'].replace('#', '')
                
                # 应用字体配置
                if 'heading' in fonts:
                    export_config['font_family'] = fonts['heading']
        
        # 应用演示风格配置
        if presentation_style:
            style_config = self.get_presentation_style_config(presentation_style)
            if style_config:
                layout = style_config.get('layout', {})
                if 'title_font_size' in layout:
                    export_config['title_font_size'] = layout['title_font_size']
                if 'content_font_size' in layout:
                    export_config['content_font_size'] = layout['content_font_size']
        
        return export_config
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "themes": {
                "default": {
                    "name": "Default",
                    "description": "Default theme",
                    "colors": {
                        "light": {
                            "primary": "#3B82F6",
                            "secondary": "#1F2937",
                            "accent": "#60A5FA",
                            "background": "#FFFFFF",
                            "text": "#1F2937",
                            "heading": "#111827",
                            "muted": "#6B7280"
                        },
                        "dark": {
                            "primary": "#60A5FA",
                            "secondary": "#E5E7EB",
                            "accent": "#93C5FD",
                            "background": "#111827",
                            "text": "#E5E7EB",
                            "heading": "#F9FAFB",
                            "muted": "#9CA3AF"
                        }
                    },
                    "fonts": {
                        "heading": "Arial",
                        "body": "Arial"
                    },
                    "borderRadius": "0.5rem",
                    "transitions": {
                        "default": "all 0.2s ease-in-out"
                    },
                    "shadows": {
                        "light": {
                            "card": "0 1px 3px rgba(0,0,0,0.12)",
                            "button": "0 2px 4px rgba(59,130,246,0.1)"
                        },
                        "dark": {
                            "card": "0 1px 3px rgba(0,0,0,0.3)",
                            "button": "0 2px 4px rgba(96,165,250,0.2)"
                        }
                    }
                }
            },
            "presentation_styles": {
                "professional": {
                    "name": "专业",
                    "description": "正式商务演示风格",
                    "layout": {
                        "title_font_size": 32,
                        "content_font_size": 18,
                        "spacing": "standard"
                    }
                }
            }
        }
    
    def reload_config(self):
        """重新加载配置"""
        self._load_themes_config.cache_clear()
        logger.info("主题配置已重新加载")


# 全局实例
theme_config_service = ThemeConfigService() 