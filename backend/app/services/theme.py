"""
自定义主题业务逻辑层
"""

from typing import List, Optional
# from uuid import UUID  # 不再需要UUID类型
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import CustomTheme
from app.repositories.theme import CustomThemeRepository
from app.repositories.user import UserRepository
from app.schemas.theme import (
    CustomThemeCreate, 
    CustomThemeUpdate, 
    CustomThemeResponse,
    CustomThemeListResponse
)


class CustomThemeService:
    """自定义主题服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CustomThemeRepository(db)
    
    async def create_theme(
        self, 
        create_data: CustomThemeCreate, 
        user_id: str
    ) -> CustomThemeResponse:
        """创建自定义主题"""
        try:
            theme = await self.repository.create_custom_theme(create_data, user_id)
            
            # 创建响应对象
            response = CustomThemeResponse.model_validate(theme)
            
            # 尝试获取用户信息以设置用户名称
            try:
                user_repo = UserRepository(self.db)
                user = await user_repo.get_by_id(user_id)
                if user:
                    response.user_name = user.name
            except Exception as e:
                # 如果获取用户信息失败，不影响主题创建
                pass
                
            return response
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建主题失败: {str(e)}"
            )
    
    async def get_theme_by_id(
        self, 
        theme_id: str, 
        user_id: Optional[str] = None
    ) -> CustomThemeResponse:
        """根据ID获取主题"""
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        # 检查访问权限
        if not theme.is_public and user_id != theme.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该主题"
            )
        
        # 创建响应对象
        response = CustomThemeResponse.model_validate(theme)
        
        # 手动设置用户名称
        if theme.user and hasattr(theme.user, 'name'):
            response.user_name = theme.user.name
        else:
            response.user_name = "Unknown"
            
        return response
    
    async def update_theme(
        self, 
        theme_id: str, 
        update_data: CustomThemeUpdate, 
        user_id: str
    ) -> CustomThemeResponse:
        """更新主题"""
        # 检查主题是否存在及权限
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        if theme.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改该主题"
            )
        
        # 更新主题
        try:
            updated_theme = await self.repository.update_custom_theme(
                theme_id, update_data
            )
            if not updated_theme:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="更新主题失败"
                )
            
            # 创建响应对象
            response = CustomThemeResponse.model_validate(updated_theme)
            
            # 手动设置用户名称
            if updated_theme.user and hasattr(updated_theme.user, 'name'):
                response.user_name = updated_theme.user.name
            else:
                response.user_name = "Unknown"
                
            return response
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新主题失败: {str(e)}"
            )
    
    async def delete_theme(self, theme_id: str, user_id: str) -> bool:
        """删除主题"""
        # 检查主题是否存在及权限
        theme = await self.repository.get_custom_theme_by_id(theme_id)
        if not theme:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="主题不存在"
            )
        
        if theme.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除该主题"
            )
        
        # 删除主题
        try:
            success = await self.repository.delete_custom_theme(theme_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="删除主题失败"
                )
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除主题失败: {str(e)}"
            )
    
    async def get_user_themes(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> CustomThemeListResponse:
        """获取用户的主题列表"""
        try:
            themes, total = await self.repository.get_user_custom_themes(
                user_id, skip, limit
            )
            
            # 创建响应对象列表
            theme_responses = []
            for theme in themes:
                response = CustomThemeResponse.model_validate(theme)
                
                # 手动设置用户名称
                if theme.user and hasattr(theme.user, 'name'):
                    response.user_name = theme.user.name
                else:
                    response.user_name = "Unknown"
                    
                theme_responses.append(response)
            
            return CustomThemeListResponse(
                themes=theme_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取主题列表失败: {str(e)}"
            )
    
    async def get_public_themes(
        self,
        skip: int = 0, 
        limit: int = 10
    ) -> CustomThemeListResponse:
        """获取公开主题列表"""
        try:
            themes, total = await self.repository.get_public_custom_themes(
                skip, limit
            )
            
            # 创建响应对象列表
            theme_responses = []
            for theme in themes:
                response = CustomThemeResponse.model_validate(theme)
                
                # 手动设置用户名称
                if theme.user and hasattr(theme.user, 'name'):
                    response.user_name = theme.user.name
                else:
                    response.user_name = "Unknown"
                    
                theme_responses.append(response)
            
            return CustomThemeListResponse(
                themes=theme_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取公开主题列表失败: {str(e)}"
            )
    
    async def get_user_theme_count(self, user_id: str) -> int:
        """获取用户主题总数"""
        try:
            return await self.repository.get_user_custom_theme_count(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取主题统计失败: {str(e)}"
            ) 