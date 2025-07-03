"""
收藏文档业务逻辑层
"""

from typing import List
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import FavoriteDocument
from app.repositories.favorite import FavoriteRepository
from app.repositories.base_document import BaseDocumentRepository
from app.schemas.favorite import (
    FavoriteDocumentCreate, 
    FavoriteDocumentResponse,
    FavoriteDocumentListResponse
)


class FavoriteService:
    """收藏文档服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = FavoriteRepository(db)
        self.document_repository = BaseDocumentRepository(db)
    
    async def add_favorite(
        self, 
        create_data: FavoriteDocumentCreate, 
        user_id: UUID
    ) -> FavoriteDocumentResponse:
        """添加收藏文档"""
        # 检查文档是否存在
        document = await self.document_repository.get_base_document_by_id(
            create_data.document_id
        )
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文档不存在"
            )
        
        # 检查文档访问权限（用户不能收藏自己无权访问的私有文档）
        if not document.is_public and document.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权收藏该文档"
            )
        
        try:
            favorite = await self.repository.add_favorite_document(create_data, user_id)
            return FavoriteDocumentResponse.model_validate(favorite)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"添加收藏失败: {str(e)}"
            )
    
    async def remove_favorite(
        self, 
        document_id: str, 
        user_id: UUID
    ) -> bool:
        """移除收藏文档"""
        try:
            success = await self.repository.remove_favorite_document(document_id, user_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="收藏记录不存在"
                )
            return True
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"移除收藏失败: {str(e)}"
            )
    
    async def check_favorite_status(
        self, 
        document_id: str, 
        user_id: UUID
    ) -> bool:
        """检查文档是否已被收藏"""
        try:
            favorite = await self.repository.is_document_favorited(document_id, user_id)
            return favorite is not None
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"检查收藏状态失败: {str(e)}"
            )
    
    async def get_user_favorites(
        self, 
        user_id: UUID,
        skip: int = 0, 
        limit: int = 10
    ) -> FavoriteDocumentListResponse:
        """获取用户的收藏列表"""
        try:
            favorites, total = await self.repository.get_user_favorite_documents(
                user_id, skip, limit
            )
            
            favorite_responses = [
                FavoriteDocumentResponse.model_validate(fav) for fav in favorites
            ]
            
            return FavoriteDocumentListResponse(
                favorites=favorite_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取收藏列表失败: {str(e)}"
            )
    
    async def get_user_favorite_count(self, user_id: UUID) -> int:
        """获取用户收藏总数"""
        try:
            return await self.repository.get_user_favorite_count(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取收藏统计失败: {str(e)}"
            )
    
    async def get_document_favorite_count(self, document_id: str) -> int:
        """获取文档被收藏的次数"""
        try:
            return await self.repository.get_document_favorite_count(document_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取文档收藏统计失败: {str(e)}"
            ) 