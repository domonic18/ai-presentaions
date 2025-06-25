"""
主题相关的API路由
"""

from typing import Dict, Any, List
from fastapi import APIRouter

from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


async def _get_themes_impl() -> Dict[str, Any]:
    """获取可用主题列表的实现函数"""
    try:
        # 返回预设的主题列表
        themes = [
            {
                "id": "default",
                "name": "默认主题",
                "description": "简洁大方的默认主题",
                "preview_url": "/themes/default/preview.jpg",
                "color_scheme": {
                    "primary": "#3B82F6",
                    "secondary": "#64748B"
                },
                "is_system": True
            },
            {
                "id": "business",
                "name": "商务主题",
                "description": "专业商务风格主题",
                "preview_url": "/themes/business/preview.jpg",
                "color_scheme": {
                    "primary": "#1E40AF",
                    "secondary": "#475569"
                },
                "is_system": True
            },
            {
                "id": "creative",
                "name": "创意主题",
                "description": "富有创意的设计主题",
                "preview_url": "/themes/creative/preview.jpg",
                "color_scheme": {
                    "primary": "#7C3AED",
                    "secondary": "#A855F7"
                },
                "is_system": True
            },
            {
                "id": "minimal",
                "name": "简约主题",
                "description": "极简风格主题",
                "preview_url": "/themes/minimal/preview.jpg",
                "color_scheme": {
                    "primary": "#374151",
                    "secondary": "#6B7280"
                },
                "is_system": True
            },
            {
                "id": "tech",
                "name": "科技主题",
                "description": "现代科技风格主题",
                "preview_url": "/themes/tech/preview.jpg",
                "color_scheme": {
                    "primary": "#059669",
                    "secondary": "#10B981"
                },
                "is_system": True
            }
        ]
        
        logger.info(
            message="获取主题列表",
            extra_data={"theme_count": len(themes)},
            operation="get_themes"
        )
        
        return {
            "themes": themes
        }
    
    except Exception as e:
        logger.error(
            message="获取主题列表失败",
            extra_data={"error": str(e)},
            operation="get_themes_failed",
            exception=e
        )
        
        return {
            "themes": []
        }


@router.get("/")
async def get_themes_slash() -> Dict[str, Any]:
    """获取可用主题列表 - 带尾部斜杠"""
    return await _get_themes_impl()


@router.get("")
async def get_themes_no_slash() -> Dict[str, Any]:
    """获取可用主题列表 - 不带尾部斜杠"""
    return await _get_themes_impl()


@router.get("/{theme_id}")
async def get_theme_detail(theme_id: str) -> Dict[str, Any]:
    """获取主题详细信息"""
    try:
        # 这里可以根据theme_id返回具体的主题详情
        # 目前返回默认主题信息
        theme = {
            "id": theme_id,
            "name": "默认主题",
            "description": "简洁大方的默认主题",
            "preview_url": f"/themes/{theme_id}/preview.jpg",
            "color_scheme": {
                "primary": "#3B82F6",
                "secondary": "#64748B"
            },
            "is_system": True,
            "settings": {
                "font_family": "Inter",
                "font_sizes": {
                    "title": "2rem",
                    "subtitle": "1.5rem",
                    "body": "1rem"
                },
                "spacing": {
                    "margin": "2rem",
                    "padding": "1rem"
                }
            }
        }
        
        logger.info(
            message="获取主题详情",
            extra_data={"theme_id": theme_id},
            operation="get_theme_detail"
        )
        
        return theme
    
    except Exception as e:
        logger.error(
            message="获取主题详情失败",
            extra_data={"error": str(e), "theme_id": theme_id},
            operation="get_theme_detail_failed",
            exception=e
        )
        
        return {
            "error": "主题不存在"
        } 