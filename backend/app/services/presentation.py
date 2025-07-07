"""
演示文稿业务逻辑层 - 基于新架构重构
"""

from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Presentation, BaseDocument, DocumentType
from app.schemas.presentation import (
    PresentationCreate, 
    PresentationUpdate, 
    PresentationResponse,
    PresentationListResponse,
    PaginationInfo
)
from app.repositories.presentation import PresentationRepository
from app.core.logging import get_logger
from fastapi import HTTPException, status

logger = get_logger(__name__)


class PresentationService:
    """演示文稿业务逻辑服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = PresentationRepository(db)
    
    async def create_presentation(
        self, 
        create_data: PresentationCreate, 
        user_id: str
    ) -> PresentationResponse:
        """创建演示文稿"""
        try:
            presentation = await self.repository.create_presentation(create_data, user_id)
            
            # 转换为响应模型
            return PresentationResponse(
                # 基础文档信息
                id=presentation.id,
                title=presentation.base.title,
                user_id=presentation.base.user_id,
                thumbnail_url=presentation.base.thumbnail_url,
                is_public=presentation.base.is_public,
                created_at=presentation.base.created_at,
                updated_at=presentation.base.updated_at,
                
                # 演示文稿特有信息
                content=presentation.content or {},
                theme=presentation.theme,
                image_model=presentation.image_model,
                presentation_style=presentation.presentation_style,
                language=presentation.language,
                outline=presentation.outline,
                template_id=presentation.template_id,
                custom_theme_id=presentation.custom_theme_id,
                
                # 关联数据
                custom_theme=None  # TODO: 加载自定义主题信息
            )
            
        except Exception as e:
            logger.error(f"创建演示文稿失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="创建演示文稿失败"
            )
    
    async def get_presentation_by_id(
        self, 
        presentation_id: str, 
        user_id: str
    ) -> PresentationResponse:
        """获取演示文稿详情"""
        try:
            presentation = await self.repository.get_presentation_by_id(presentation_id)
            
            if not presentation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
            # 检查权限（用户可以访问自己的或公开的演示文稿）
            if presentation.base.user_id != user_id and not presentation.base.is_public:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权访问此演示文稿"
                )
            
            # 转换为响应模型
            return PresentationResponse(
                # 基础文档信息
                id=presentation.id,
                title=presentation.base.title,
                user_id=presentation.base.user_id,
                thumbnail_url=presentation.base.thumbnail_url,
                is_public=presentation.base.is_public,
                created_at=presentation.base.created_at,
                updated_at=presentation.base.updated_at,
                
                # 演示文稿特有信息
                content=presentation.content or {},
                theme=presentation.theme,
                image_model=presentation.image_model,
                presentation_style=presentation.presentation_style,
                language=presentation.language,
                outline=presentation.outline,
                template_id=presentation.template_id,
                custom_theme_id=presentation.custom_theme_id,
                
                # 关联数据
                custom_theme=None  # TODO: 加载自定义主题信息
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"获取演示文稿详情失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取演示文稿详情失败"
            )
    
    async def get_public_presentation_by_id(
        self, 
        presentation_id: str
    ) -> PresentationResponse:
        """获取公开分享的演示文稿（无需用户权限验证）"""
        try:
            presentation = await self.repository.get_presentation_by_id(presentation_id)
            
            if not presentation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
            # 只允许访问公开的演示文稿
            if not presentation.base.is_public:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在或未公开分享"
                )
            
            # 转换为响应模型
            return PresentationResponse(
                # 基础文档信息
                id=presentation.id,
                title=presentation.base.title,
                user_id=presentation.base.user_id,
                thumbnail_url=presentation.base.thumbnail_url,
                is_public=presentation.base.is_public,
                created_at=presentation.base.created_at,
                updated_at=presentation.base.updated_at,
                
                # 演示文稿特有信息
                content=presentation.content or {},
                theme=presentation.theme,
                image_model=presentation.image_model,
                presentation_style=presentation.presentation_style,
                language=presentation.language,
                outline=presentation.outline,
                template_id=presentation.template_id,
                custom_theme_id=presentation.custom_theme_id,
                
                # 关联数据
                custom_theme=None  # TODO: 加载自定义主题信息
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"获取公开分享的演示文稿失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取公开分享的演示文稿失败"
            )
    
    async def update_presentation(
        self, 
        presentation_id: str, 
        update_data: PresentationUpdate, 
        user_id: str
    ) -> PresentationResponse:
        """更新演示文稿"""
        try:
            # 先检查演示文稿是否存在且用户有权限
            existing = await self.repository.get_presentation_by_id(presentation_id)
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
            if existing.base.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权修改此演示文稿"
                )
            
            # 执行更新
            presentation = await self.repository.update_presentation(presentation_id, update_data)
            
            if not presentation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
            # 转换为响应模型
            return PresentationResponse(
                # 基础文档信息
                id=presentation.id,
                title=presentation.base.title,
                user_id=presentation.base.user_id,
                thumbnail_url=presentation.base.thumbnail_url,
                is_public=presentation.base.is_public,
                created_at=presentation.base.created_at,
                updated_at=presentation.base.updated_at,
                
                # 演示文稿特有信息
                content=presentation.content or {},
                theme=presentation.theme,
                image_model=presentation.image_model,
                presentation_style=presentation.presentation_style,
                language=presentation.language,
                outline=presentation.outline,
                template_id=presentation.template_id,
                custom_theme_id=presentation.custom_theme_id,
                
                # 关联数据
                custom_theme=None  # TODO: 加载自定义主题信息
            )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"更新演示文稿失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="更新演示文稿失败"
            )
    
    async def delete_presentation(
        self, 
        presentation_id: str, 
        user_id: str
    ) -> None:
        """删除演示文稿"""
        try:
            # 先检查演示文稿是否存在且用户有权限
            existing = await self.repository.get_presentation_by_id(presentation_id)
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
            if existing.base.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权删除此演示文稿"
                )
            
            # 执行删除（级联删除基础文档）
            success = await self.repository.delete_presentation(presentation_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="演示文稿不存在"
                )
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"删除演示文稿失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="删除演示文稿失败"
            )
    
    async def get_user_presentations(
        self, 
        user_id: str,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None
    ) -> PresentationListResponse:
        """获取用户的演示文稿列表"""
        try:
            presentations, total = await self.repository.get_user_presentations(
                user_id=user_id,
                skip=skip,
                limit=limit,
                search=search
            )
            
            # 转换为响应模型
            presentation_responses = []
            for p in presentations:
                presentation_responses.append(PresentationResponse(
                    # 基础文档信息
                    id=p.id,
                    title=p.base.title,
                    user_id=p.base.user_id,
                    thumbnail_url=p.base.thumbnail_url,
                    is_public=p.base.is_public,
                    created_at=p.base.created_at,
                    updated_at=p.base.updated_at,
                    
                    # 演示文稿特有信息
                    content=p.content or {},
                    theme=p.theme,
                    image_model=p.image_model,
                    presentation_style=p.presentation_style,
                    language=p.language,
                    outline=p.outline,
                    template_id=p.template_id,
                    custom_theme_id=p.custom_theme_id,
                    
                    # 关联数据
                    custom_theme=None
                ))
            
            # 构建分页信息
            total_pages = (total + limit - 1) // limit
            pagination = PaginationInfo(
                current_page=(skip // limit) + 1,
                page_size=limit,
                total=total,
                total_pages=total_pages
            )
            
            return PresentationListResponse(
                data=presentation_responses,
                pagination=pagination
            )
            
        except Exception as e:
            logger.error(f"获取用户演示文稿列表失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取演示文稿列表失败"
            )
    
    async def get_public_presentations(
        self,
        skip: int = 0,
        limit: int = 10,
        search: Optional[str] = None
    ) -> PresentationListResponse:
        """获取公开的演示文稿列表"""
        try:
            presentations, total = await self.repository.get_public_presentations(
                skip=skip,
                limit=limit,
                search=search
            )
            
            # 转换为响应模型
            presentation_responses = []
            for p in presentations:
                presentation_responses.append(PresentationResponse(
                    # 基础文档信息
                    id=p.id,
                    title=p.base.title,
                    user_id=p.base.user_id,
                    thumbnail_url=p.base.thumbnail_url,
                    is_public=p.base.is_public,
                    created_at=p.base.created_at,
                    updated_at=p.base.updated_at,
                    
                    # 演示文稿特有信息
                    content=p.content or {},
                    theme=p.theme,
                    image_model=p.image_model,
                    presentation_style=p.presentation_style,
                    language=p.language,
                    outline=p.outline,
                    template_id=p.template_id,
                    custom_theme_id=p.custom_theme_id,
                    
                    # 关联数据
                    custom_theme=None
                ))
            
            # 构建分页信息
            total_pages = (total + limit - 1) // limit
            pagination = PaginationInfo(
                current_page=(skip // limit) + 1,
                page_size=limit,
                total=total,
                total_pages=total_pages
            )
            
            return PresentationListResponse(
                data=presentation_responses,
                pagination=pagination
            )
            
        except Exception as e:
            logger.error(f"获取公开演示文稿列表失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取公开演示文稿列表失败"
            )


 