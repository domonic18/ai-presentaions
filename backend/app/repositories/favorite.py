"""
收藏文档数据访问层
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.sql import and_
from sqlalchemy.sql.functions import count
from sqlalchemy.orm import selectinload

from app.models import FavoriteDocument, BaseDocument
from app.schemas.favorite import FavoriteDocumentCreate
from .base import BaseRepository


class FavoriteDocumentRepository(BaseRepository):
    """收藏文档Repository"""
    
    @property
    def model(self):
        return FavoriteDocument
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    async def add_favorite_document(
        self, 
        create_data: FavoriteDocumentCreate, 
        user_id: str
    ) -> FavoriteDocument:
        """添加收藏文档"""
        # 检查是否已经收藏
        existing = await self.is_document_favorited(create_data.document_id, user_id)
        if existing:
            return existing
        
        from app.utils.cuid import generate_cuid
        
        db_favorite = FavoriteDocument(
            id=generate_cuid(),
            document_id=create_data.document_id,
            user_id=user_id
        )
        
        self.db.add(db_favorite)
        await self.db.commit()
        await self.db.refresh(db_favorite)
        return db_favorite
    
    async def remove_favorite_document(
        self, 
        document_id: str, 
        user_id: str
    ) -> bool:
        """移除收藏文档"""
        stmt = delete(FavoriteDocument).where(
            and_(
                FavoriteDocument.document_id == document_id,
                FavoriteDocument.user_id == user_id
            )
        )
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def is_document_favorited(
        self, 
        document_id: str, 
        user_id: str
    ) -> Optional[FavoriteDocument]:
        """检查文档是否已被收藏"""
        stmt = select(FavoriteDocument).where(
            and_(
                FavoriteDocument.document_id == document_id,
                FavoriteDocument.user_id == user_id
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def get_user_favorite_documents(
        self, 
        user_id: str,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[FavoriteDocument], int]:
        """获取用户的收藏文档列表"""
        # 构建查询条件，包含关联的文档信息
        stmt = (
            select(FavoriteDocument)
            .options(selectinload(FavoriteDocument.document))
            .where(FavoriteDocument.user_id == user_id)
            .order_by(FavoriteDocument.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        
        count_stmt = select(count(FavoriteDocument.id)).where(FavoriteDocument.user_id == user_id)
        
        # 执行查询
        result = await self.db.execute(stmt)
        favorites = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(favorites), total
    
    async def get_user_favorite_count(self, user_id: str) -> int:
        """获取用户收藏文档总数"""
        stmt = select(count(FavoriteDocument.id)).where(FavoriteDocument.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0
    
    async def get_document_favorite_count(self, document_id: str) -> int:
        """获取文档被收藏的次数"""
        stmt = select(count(FavoriteDocument.id)).where(FavoriteDocument.document_id == document_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0 