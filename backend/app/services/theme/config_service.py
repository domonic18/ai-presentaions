"""
主题配置服务
专注于从配置文件加载主题配置，确保前后端一致性
"""
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from functools import lru_cache

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ThemeConfigService:
    """主题配置服务 - 重构版本"""
    
    def __init__(self):
        # 主题配置文件路径
        project_root = Path(__file__).parent.parent.parent.parent.parent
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
    ) -> Optional[Dict[str, Any]]:
        """
        转换主题配置为导出格式
        
        Args:
            theme_name: 主题名称
            presentation_style: 演示风格
            mode: 模式（light/dark）
            
        Returns:
            导出格式的主题配置
        """
        try:
            export_config = {}
            
            # 处理主题配置
            if theme_name:
                theme_config = self.get_theme_config(theme_name)
                if theme_config:
                    export_config.update(self._convert_theme_colors(theme_config, mode))
            
            # 处理演示风格配置
            if presentation_style:
                style_config = self.get_presentation_style_config(presentation_style)
                if style_config:
                    export_config.update(self._convert_style_fonts(style_config))
            
            return export_config if export_config else None
            
        except Exception as e:
            logger.error(f"转换主题配置失败: {e}")
            return None
    
    def _convert_theme_colors(self, theme_config: Dict[str, Any], mode: str) -> Dict[str, Any]:
        """转换主题颜色配置"""
        colors = theme_config.get('colors', {})
        mode_colors = colors.get(mode, {})
        
        return {
            "background_color": mode_colors.get('background', '#FFFFFF'),
            "primary_color": mode_colors.get('primary', '#000000'),
            "secondary_color": mode_colors.get('secondary', '#666666'),
            "accent_color": mode_colors.get('accent', '#0066CC')
        }
    
    def _convert_style_fonts(self, style_config: Dict[str, Any]) -> Dict[str, Any]:
        """转换演示风格字体配置"""
        typography = style_config.get('typography', {})
        
        return {
            "font_family": typography.get('fontFamily', 'Microsoft YaHei'),
            "title_font_size": typography.get('titleSize', 32),
            "content_font_size": typography.get('contentSize', 18)
        }
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            "themes": {
                "default": {
                    "name": "默认主题",
                    "colors": {
                        "light": {
                            "background": "#FFFFFF",
                            "primary": "#000000",
                            "secondary": "#666666",
                            "accent": "#0066CC"
                        }
                    }
                }
            },
            "presentation_styles": {
                "business": {
                    "name": "商务风格",
                    "typography": {
                        "fontFamily": "Microsoft YaHei",
                        "titleSize": 32,
                        "contentSize": 18
                    }
                }
            }
        }
    
    def list_available_themes(self) -> List[Dict[str, Any]]:
        """列出可用主题"""
        themes = self.get_all_themes()
        return [
            {
                "id": theme_id,
                "name": theme_config.get("name", theme_id),
                "description": theme_config.get("description", ""),
                "preview": theme_config.get("preview", {})
            }
            for theme_id, theme_config in themes.items()
        ]
    
    def list_available_styles(self) -> List[Dict[str, Any]]:
        """列出可用演示风格"""
        styles = self.get_all_presentation_styles()
        return [
            {
                "id": style_id,
                "name": style_config.get("name", style_id),
                "description": style_config.get("description", ""),
                "typography": style_config.get("typography", {})
            }
            for style_id, style_config in styles.items()
        ]
    
    def validate_theme_config(self, theme_config: Dict[str, Any]) -> bool:
        """验证主题配置的有效性"""
        try:
            # 检查必需字段
            required_fields = ["name", "colors"]
            for field in required_fields:
                if field not in theme_config:
                    logger.warning(f"主题配置缺少必需字段: {field}")
                    return False
            
            # 检查颜色配置
            colors = theme_config.get("colors", {})
            if not isinstance(colors, dict):
                logger.warning("主题颜色配置必须是字典类型")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"验证主题配置失败: {e}")
            return False 