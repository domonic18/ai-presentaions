"""
PPTX主题管理器
专门处理PPTX导出中的主题相关逻辑
"""
from typing import Dict, Any, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)


class ThemeManager:
    """PPTX主题管理器"""
    
    def __init__(self):
        self.logger = logger
    
    def get_theme_config(self, theme_config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        获取主题配置
        
        Args:
            theme_config: 输入的主题配置
            
        Returns:
            处理后的主题配置
        """
        default_theme = self._get_default_theme()
        
        if not theme_config:
            return default_theme
        
        # 记录主题配置信息
        self._log_theme_info(theme_config)
        
        # 从主题配置服务获取完整配置
        self._apply_theme_service_config(theme_config, default_theme)
        
        # 应用传入的配置覆盖默认值
        self._apply_override_config(theme_config, default_theme)
        
        return default_theme
    
    def _get_default_theme(self) -> Dict[str, Any]:
        """获取默认主题配置"""
        return {
            "background_color": "#FFFFFF",
            "primary_color": "#000000", 
            "secondary_color": "#666666",
            "accent_color": "#0066CC",
            "font_family": "Microsoft YaHei",
            "title_font_size": 32,
            "content_font_size": 18
        }
    
    def _log_theme_info(self, theme_config: Dict[str, Any]):
        """记录主题配置信息"""
        theme_name = theme_config.get("theme", "default")
        self.logger.info(
            "处理主题配置",
            extra_data={
                "theme": theme_name,
                "image_model": theme_config.get("image_model"),
                "presentation_style": theme_config.get("presentation_style"),
                "language": theme_config.get("language", "zh-CN")
            }
        )
    
    def _apply_theme_service_config(self, theme_config: Dict[str, Any], default_theme: Dict[str, Any]):
        """应用主题配置服务的配置"""
        try:
            from app.services.theme import theme_config_service
            
            theme_name = theme_config.get("theme")
            presentation_style = theme_config.get("presentation_style")
            
            # 获取主题特定配置
            if theme_name and theme_name != "default":
                theme_specific_config = theme_config_service.convert_theme_for_export(
                    theme_name=theme_name,
                    mode="light"
                )
                if theme_specific_config:
                    default_theme.update(theme_specific_config)
            
            # 获取演示风格配置
            if presentation_style:
                style_config = theme_config_service.convert_theme_for_export(
                    presentation_style=presentation_style
                )
                if style_config:
                    default_theme.update(style_config)
                    
        except Exception as e:
            self.logger.warning(f"获取主题配置服务失败: {e}")
    
    def _apply_override_config(self, theme_config: Dict[str, Any], default_theme: Dict[str, Any]):
        """应用覆盖配置"""
        for key, value in theme_config.items():
            if value is not None:
                default_theme[key] = value
    
    def get_background_fill(self, theme: Dict[str, Any]) -> Optional[Dict[str, str]]:
        """
        获取背景填充配置
        
        Args:
            theme: 主题配置
            
        Returns:
            背景填充配置
        """
        background_color = theme.get("background_color", "#FFFFFF")
        if background_color.startswith("#"):
            background_color = background_color[1:]
        
        return {"color": background_color}
    
    def get_font_config(self, theme: Dict[str, Any], font_type: str = "content") -> Dict[str, Any]:
        """
        获取字体配置
        
        Args:
            theme: 主题配置
            font_type: 字体类型（title/content）
            
        Returns:
            字体配置
        """
        if font_type == "title":
            return {
                "size": theme.get("title_font_size", 32),
                "bold": True,
                "color": theme.get("primary_color", "#000000").replace("#", ""),
                "name": theme.get("font_family", "Microsoft YaHei")
            }
        else:
            return {
                "size": theme.get("content_font_size", 18),
                "bold": False,
                "color": theme.get("primary_color", "#000000").replace("#", ""),
                "name": theme.get("font_family", "Microsoft YaHei")
            } 