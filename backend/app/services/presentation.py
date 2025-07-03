"""
演示文稿业务逻辑层
"""

from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Presentation
from app.repositories.presentation import PresentationRepository
from app.schemas.presentation import (
    PresentationCreate, 
    PresentationUpdate, 
    PresentationResponse,
    PresentationListResponse,
    PaginationInfo
)


class PresentationService:
    """演示文稿服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = PresentationRepository(db)
    
    async def create_presentation(
        self, 
        create_data: PresentationCreate, 
        user_id: UUID
    ) -> PresentationResponse:
        """创建演示文稿"""
        try:
            presentation = await self.repository.create_presentation(create_data, user_id)
            return PresentationResponse.model_validate(presentation)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建演示文稿失败: {str(e)}"
            )
    
    async def get_presentation_by_id(
        self, 
        presentation_id: str, 
        user_id: Optional[UUID] = None
    ) -> PresentationResponse:
        """根据ID获取演示文稿"""
        presentation = await self.repository.get_presentation_by_id(presentation_id)
        
        if not presentation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="演示文稿不存在"
            )
        
        # 检查访问权限
        if not presentation.base.is_public and user_id != presentation.base.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该演示文稿"
            )
        
        return PresentationResponse.model_validate(presentation)
    
    async def update_presentation(
        self, 
        presentation_id: str, 
        update_data: PresentationUpdate, 
        user_id: UUID
    ) -> PresentationResponse:
        """更新演示文稿"""
        # 检查演示文稿是否存在及权限
        presentation = await self.repository.get_presentation_by_id(presentation_id)
        if not presentation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="演示文稿不存在"
            )
        
        if presentation.base.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改该演示文稿"
            )
        
        # 更新演示文稿
        try:
            updated_presentation = await self.repository.update_presentation(
                presentation_id, update_data
            )
            if not updated_presentation:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="更新演示文稿失败"
                )
            
            return PresentationResponse.model_validate(updated_presentation)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新演示文稿失败: {str(e)}"
            )
    
    async def delete_presentation(
        self, 
        presentation_id: str, 
        user_id: UUID
    ) -> bool:
        """删除演示文稿"""
        # 检查演示文稿是否存在及权限
        presentation = await self.repository.get_presentation_by_id(presentation_id)
        if not presentation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="演示文稿不存在"
            )
        
        if presentation.base.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除该演示文稿"
            )
        
        # 删除演示文稿
        try:
            success = await self.repository.delete_presentation(presentation_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="删除演示文稿失败"
                )
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除演示文稿失败: {str(e)}"
            )
    
    async def get_user_presentations(
        self, 
        user_id: UUID,
        skip: int = 0, 
        limit: int = 10,
        search: Optional[str] = None
    ) -> PresentationListResponse:
        """获取用户的演示文稿列表"""
        try:
            presentations, total = await self.repository.get_user_presentations(
                user_id, skip, limit, search
            )
            
            presentation_responses = [
                PresentationResponse.model_validate(pres) for pres in presentations
            ]
            
            # 计算分页信息
            page_size = limit
            current_page = (skip // page_size) + 1
            total_pages = (total + page_size - 1) // page_size
            
            pagination = PaginationInfo(
                current_page=current_page,
                page_size=page_size,
                total=total,
                total_pages=total_pages
            )
            
            return PresentationListResponse(
                data=presentation_responses,
                pagination=pagination
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取演示文稿列表失败: {str(e)}"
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
                skip, limit, search
            )
            
            presentation_responses = [
                PresentationResponse.model_validate(pres) for pres in presentations
            ]
            
            # 计算分页信息
            page_size = limit
            current_page = (skip // page_size) + 1
            total_pages = (total + page_size - 1) // page_size
            
            pagination = PaginationInfo(
                current_page=current_page,
                page_size=page_size,
                total=total,
                total_pages=total_pages
            )
            
            return PresentationListResponse(
                data=presentation_responses,
                pagination=pagination
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取公开演示文稿列表失败: {str(e)}"
            )
    
    async def get_user_presentation_count(self, user_id: UUID) -> int:
        """获取用户演示文稿总数"""
        try:
            return await self.repository.get_user_presentation_count(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取演示文稿统计失败: {str(e)}"
            )


 