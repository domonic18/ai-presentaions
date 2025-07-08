"""
自定义主题业务逻辑层
重构后的简洁版本
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CustomTheme, BaseDocument, DocumentType
from app.schemas.theme import (
    CustomThemeCreate, 
    CustomThemeUpdate, 
    CustomThemeResponse,
    CustomThemeListResponse
)
from app.repositories.theme import CustomThemeRepository
from app.core.logging import get_logger
from fastapi import HTTPException, status

logger = get_logger(__name__)


class CustomThemeService:
    """自定义主题业务逻辑服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CustomThemeRepository(db)
    
    async def create_custom_theme(
        self, 
        create_data: CustomThemeCreate, 
        user_id: str
    ) -> CustomThemeResponse:
        """创建自定义主题"""
        try:
            logger.info(
                "创建自定义主题",
                extra_data={
                    "theme_name": create_data.name,
                    "is_public": create_data.is_public
                },
                user_id=user_id,
                operation="create_custom_theme"
            )
            
            theme = await self.repository.create_custom_theme(create_data, user_id)
            return CustomThemeResponse.model_validate(theme)
            
        except Exception as e:
            logger.error(
                "创建自定义主题失败",
                exception=e,
                user_id=user_id,
                operation="create_custom_theme_error"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建主题失败: {str(e)}"
            )
    
    async def get_custom_theme_by_id(
        self, 
        theme_id: str, 
        user_id: str
    ) -> Optional[CustomThemeResponse]:
        """获取自定义主题"""
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        if not theme:
            return None
        
        # 权限检查：只有创建者或公开主题才能访问
        if theme.user_id != user_id and not theme.is_public:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此主题"
            )
        
        return CustomThemeResponse.model_validate(theme)
    
    async def list_user_custom_themes(
        self, 
        user_id: str,
        skip: int = 0,
        limit: int = 20
    ) -> CustomThemeListResponse:
        """获取用户的自定义主题列表"""
        try:
            themes, total = await self.repository.get_custom_themes_by_user(
                user_id, skip, limit
            )
            
            theme_responses = [
                CustomThemeResponse.model_validate(theme) 
                for theme in themes
            ]
            
            return CustomThemeListResponse(
                themes=theme_responses,
                total=total
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取主题列表失败: {str(e)}"
            )
    
    async def list_public_custom_themes(
        self,
        skip: int = 0,
        limit: int = 20
    ) -> CustomThemeListResponse:
        """获取公开的自定义主题列表"""
        try:
            themes, total = await self.repository.get_public_custom_themes(
                skip, limit
            )
            
            theme_responses = [
                CustomThemeResponse.model_validate(theme) 
                for theme in themes
            ]
            
            return CustomThemeListResponse(
                themes=theme_responses,
                total=total
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取公开主题列表失败: {str(e)}"
            )
    
    async def update_custom_theme(
        self, 
        theme_id: str, 
        update_data: CustomThemeUpdate, 
        user_id: str
    ) -> Optional[CustomThemeResponse]:
        """更新自定义主题"""
        # 先检查主题是否存在且属于用户
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        if theme.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改此主题"
            )
        
        try:
            logger.info(
                "更新自定义主题",
                extra_data={
                    "theme_id": theme_id,
                    "theme_name": theme.name
                },
                user_id=user_id,
                operation="update_custom_theme"
            )
            
            updated_theme = await self.repository.update_custom_theme(
                theme_id, update_data
            )
            
            if updated_theme:
                return CustomThemeResponse.model_validate(updated_theme)
            return None
            
        except Exception as e:
            logger.error(
                "更新自定义主题失败",
                exception=e,
                extra_data={"theme_id": theme_id},
                user_id=user_id,
                operation="update_custom_theme_error"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新主题失败: {str(e)}"
            )
    
    async def delete_custom_theme(
        self, 
        theme_id: str, 
        user_id: str
    ) -> bool:
        """删除自定义主题"""
        # 先检查主题是否存在且属于用户
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        if theme.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此主题"
            )
        
        try:
            logger.info(
                "删除自定义主题",
                extra_data={
                    "theme_id": theme_id,
                    "theme_name": theme.name
                },
                user_id=user_id,
                operation="delete_custom_theme"
            )
            
            return await self.repository.delete_custom_theme(theme_id)
            
        except Exception as e:
            logger.error(
                "删除自定义主题失败",
                exception=e,
                extra_data={"theme_id": theme_id},
                user_id=user_id,
                operation="delete_custom_theme_error"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除主题失败: {str(e)}"
            ) 