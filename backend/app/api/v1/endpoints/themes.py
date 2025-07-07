"""
主题相关的API路由
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.theme import (
    CustomThemeCreate,
    CustomThemeUpdate,
    CustomThemeResponse,
    CustomThemeListResponse
)
from app.services.theme import CustomThemeService
from app.utils.logging_utils import get_logger

router = APIRouter()
logger = get_logger(__name__)


# # 系统预设主题数据
# SYSTEM_THEMES = [
#             {
#                 "id": "default",
#                 "name": "默认主题",
#                 "description": "简洁大方的默认主题",
#                 "preview_url": "/themes/default/preview.jpg",
#                 "color_scheme": {
#                     "primary": "#3B82F6",
#                     "secondary": "#64748B"
#                 },
#                 "is_system": True
#             },
#             {
#                 "id": "business",
#                 "name": "商务主题",
#                 "description": "专业商务风格主题",
#                 "preview_url": "/themes/business/preview.jpg",
#                 "color_scheme": {
#                     "primary": "#1E40AF",
#                     "secondary": "#475569"
#                 },
#                 "is_system": True
#             },
#             {
#                 "id": "creative",
#                 "name": "创意主题",
#                 "description": "富有创意的设计主题",
#                 "preview_url": "/themes/creative/preview.jpg",
#                 "color_scheme": {
#                     "primary": "#7C3AED",
#                     "secondary": "#A855F7"
#                 },
#                 "is_system": True
#             },
#             {
#                 "id": "minimal",
#                 "name": "简约主题",
#                 "description": "极简风格主题",
#                 "preview_url": "/themes/minimal/preview.jpg",
#                 "color_scheme": {
#                     "primary": "#374151",
#                     "secondary": "#6B7280"
#                 },
#                 "is_system": True
#             },
#             {
#                 "id": "tech",
#                 "name": "科技主题",
#                 "description": "现代科技风格主题",
#                 "preview_url": "/themes/tech/preview.jpg",
#                 "color_scheme": {
#                     "primary": "#059669",
#                     "secondary": "#10B981"
#                 },
#                 "is_system": True
#             }
#         ]
        

# @router.get("/", response_model=Dict[str, Any])
# async def get_themes(
#     include_custom: bool = Query(True, description="是否包含自定义主题"),
#     include_public: bool = Query(True, description="是否包含公开主题"),
#     current_user: User = Depends(get_current_user),
#     db: AsyncSession = Depends(get_db)
# ):
#     """获取可用主题列表（系统主题 + 自定义主题）"""
#     logger.info(f"获取主题列表: user_id={current_user.id}, include_custom={include_custom}")
    
#     try:
#         # 系统预设主题
#         all_themes = SYSTEM_THEMES.copy()
        
#         # 获取自定义主题
#         if include_custom:
#             service = CustomThemeService(db)
#             custom_themes_result = await service.get_user_themes(current_user.id)
            
#             # 转换自定义主题格式
#             for theme in custom_themes_result.themes:
#                 all_themes.append({
#                     "id": theme.id,
#                     "name": theme.name,
#                     "description": theme.description,
#                     "preview_url": theme.logo_url,
#                     "is_system": False,
#                     "is_public": theme.is_public,
#                     "created_at": theme.created_at.isoformat(),
#                     "theme_data": theme.theme_data
#                 })
        
#         # 获取公开自定义主题
#         if include_public:
#             service = CustomThemeService(db)
#             public_themes_result = await service.get_public_themes()
            
#             # 过滤掉当前用户的主题（避免重复）
#             for theme in public_themes_result.themes:
#                 if theme.user_id != current_user.id:
#                     all_themes.append({
#                         "id": theme.id,
#                         "name": theme.name,
#                         "description": theme.description,
#                         "preview_url": theme.logo_url,
#                         "is_system": False,
#                         "is_public": True,
#                         "created_at": theme.created_at.isoformat(),
#                         "theme_data": theme.theme_data
#                     })
        
#         logger.info(f"成功获取主题列表: total={len(all_themes)}")
#         return {"themes": all_themes}
    
#     except Exception as e:
#         logger.error(f"获取主题列表失败: {str(e)}")
#         return {"themes": SYSTEM_THEMES}


# @router.get("/{theme_id}")
# async def get_theme_detail(
#     theme_id: str,
#     current_user: User = Depends(get_current_user),
#     db: AsyncSession = Depends(get_db)
# ):
#     """获取主题详细信息"""
#     logger.info(f"获取主题详情: theme_id={theme_id}, user_id={current_user.id}")
    
#     try:
#         # 先查找系统主题
#         for theme in SYSTEM_THEMES:
#             if theme["id"] == theme_id:
#                 logger.info(f"找到系统主题: theme_id={theme_id}")
#                 return {
#                     **theme,
#             "settings": {
#                 "font_family": "Inter",
#                 "font_sizes": {
#                     "title": "2rem",
#                     "subtitle": "1.5rem",
#                     "body": "1rem"
#                 },
#                 "spacing": {
#                     "margin": "2rem",
#                     "padding": "1rem"
#                 }
#             }
#         }
        
#         # 查找自定义主题
#         service = CustomThemeService(db)
#         theme = await service.get_theme_by_id(theme_id, current_user.id)
        
#         if theme:
#             logger.info(f"找到自定义主题: theme_id={theme_id}")
#             return {
#                 "id": theme.id,
#                 "name": theme.name,
#                 "description": theme.description,
#                 "preview_url": theme.logo_url,
#                 "is_system": False,
#                 "is_public": theme.is_public,
#                 "created_at": theme.created_at.isoformat(),
#                 "theme_data": theme.theme_data
#             }
        
#         logger.warning(f"主题不存在: theme_id={theme_id}")
#         return {"error": "主题不存在"}
    
#     except Exception as e:
#         logger.error(f"获取主题详情失败: {str(e)}")
#         return {"error": "获取主题详情失败"}


# 自定义主题管理
@router.post("/custom", response_model=CustomThemeResponse, status_code=201)
async def create_custom_theme(
    theme_data: CustomThemeCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建自定义主题"""
    logger.info(f"创建自定义主题: user_id={current_user.id}, name={theme_data.name}")
    
    service = CustomThemeService(db)
    theme = await service.create_theme(theme_data, current_user.id)
    
    logger.info(f"成功创建自定义主题: theme_id={theme.id}")
    return theme


@router.get("/custom/list", response_model=CustomThemeListResponse)
async def get_custom_themes(
    skip: int = Query(0, ge=0, description="跳过的主题数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的主题数量"),
    include_public: bool = Query(False, description="是否包含公开主题"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的自定义主题列表"""
    logger.info(f"获取自定义主题列表: user_id={current_user.id}")
    
    service = CustomThemeService(db)
    
    if include_public:
        result = await service.get_public_themes(skip, limit)
    else:
        result = await service.get_user_themes(current_user.id, skip, limit)
    
    logger.info(f"成功获取自定义主题列表: total={result.total}")
    return result


@router.put("/custom/{theme_id}", response_model=CustomThemeResponse)
async def update_custom_theme(
    theme_id: str,
    update_data: CustomThemeUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新自定义主题"""
    logger.info(f"更新自定义主题: theme_id={theme_id}, user_id={current_user.id}")
    
    service = CustomThemeService(db)
    theme = await service.update_theme(theme_id, update_data, current_user.id)
    
    logger.info(f"成功更新自定义主题: theme_id={theme.id}")
    return theme


@router.delete("/custom/{theme_id}", status_code=204)
async def delete_custom_theme(
    theme_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除自定义主题"""
    logger.info(f"删除自定义主题: theme_id={theme_id}, user_id={current_user.id}")
    
    service = CustomThemeService(db)
    await service.delete_theme(theme_id, current_user.id)
    
    logger.info(f"成功删除自定义主题: theme_id={theme_id}")


@router.get("/public/list", response_model=CustomThemeListResponse)
async def get_public_themes(
    skip: int = Query(0, ge=0, description="跳过的主题数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的主题数量"),
    db: AsyncSession = Depends(get_db)
):
    """获取公开主题列表（无需认证）"""
    logger.info("获取公开主题列表")
    
    service = CustomThemeService(db)
    result = await service.get_public_themes(skip, limit)
    
    logger.info(f"成功获取公开主题列表: total={result.total}")
    return result 