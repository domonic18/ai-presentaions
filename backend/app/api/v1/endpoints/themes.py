"""
主题相关的API路由
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException, status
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
    theme = await service.create_custom_theme(theme_data, current_user.id)
    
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
        # 返回并集：用户主题 + 公开主题
        result = await service.list_user_and_public_custom_themes(current_user.id, skip, limit)
    else:
        result = await service.list_user_custom_themes(current_user.id, skip, limit)
    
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
    theme = await service.update_custom_theme(theme_id, update_data, current_user.id)
    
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
    await service.delete_custom_theme(theme_id, current_user.id)
    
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
    result = await service.list_public_custom_themes(skip, limit)
    
    logger.info(f"成功获取公开主题列表: total={result.total}")
    return result 


@router.get("/custom/{theme_id}", response_model=CustomThemeResponse)
async def get_custom_theme(
    theme_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取自定义主题详情"""
    logger.info(f"获取自定义主题详情: theme_id={theme_id}, user_id={current_user.id}")
    
    service = CustomThemeService(db)
    try:
        theme = await service.get_custom_theme_by_id(theme_id, current_user.id)
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        logger.info(f"成功获取自定义主题详情: theme_id={theme_id}")
        return theme
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取主题详情失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取主题详情失败: {str(e)}"
        )