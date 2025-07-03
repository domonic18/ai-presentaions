"""
基础文档数据访问层
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from sqlalchemy.sql.functions import count
from sqlalchemy.orm import selectinload

from app.models import BaseDocument, DocumentType
from app.schemas.base_document import BaseDocumentCreate, BaseDocumentUpdate
from app.utils.cuid import generate_cuid
from .base import BaseRepository


class BaseDocumentRepository(BaseRepository):
    """基础文档Repository"""
    
    @property
    def model(self):
        return BaseDocument
    
    def __init__(self, db: AsyncSession):
        super().__init__(db)
    
    @property
    def model(self):
        return BaseDocument
    
    async def create_base_document(
        self, 
        create_data: BaseDocumentCreate, 
        user_id: str
    ) -> BaseDocument:
        """创建基础文档"""
        db_document = BaseDocument(
            id=generate_cuid(),
            title=create_data.title,
            type=create_data.type,
            user_id=user_id,
            thumbnail_url=create_data.thumbnail_url,
            is_public=create_data.is_public,
            document_type=create_data.document_type
        )
        
        self.db.add(db_document)
        await self.db.commit()
        await self.db.refresh(db_document)
        return db_document
    
    async def get_base_document_by_id(self, document_id: str) -> Optional[BaseDocument]:
        """根据ID获取基础文档"""
        stmt = select(BaseDocument).where(BaseDocument.id == document_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
    
    async def update_base_document(
        self, 
        document_id: str, 
        update_data: BaseDocumentUpdate
    ) -> Optional[BaseDocument]:
        """更新基础文档"""
        # 构建更新数据
        update_values = {}
        for field, value in update_data.model_dump(exclude_unset=True).items():
            if value is not None:
                update_values[field] = value
        
        if not update_values:
            return await self.get_base_document_by_id(document_id)
        
        stmt = (
            update(BaseDocument)
            .where(BaseDocument.id == document_id)
            .values(**update_values)
            .returning(BaseDocument)
        )
        
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.scalar_one_or_none()
    
    async def delete_base_document(self, document_id: str) -> bool:
        """删除基础文档"""
        stmt = delete(BaseDocument).where(BaseDocument.id == document_id)
        result = await self.db.execute(stmt)
        await self.db.commit()
        return result.rowcount > 0
    
    async def get_user_documents(
        self, 
        user_id: str, 
        document_type: Optional[DocumentType] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[BaseDocument], int]:
        """获取用户的文档列表"""
        # 构建查询条件
        stmt = select(BaseDocument).where(BaseDocument.user_id == user_id)
        count_stmt = select(count(BaseDocument.id)).where(BaseDocument.user_id == user_id)
        
        if document_type:
            stmt = stmt.where(BaseDocument.type == document_type)
            count_stmt = count_stmt.where(BaseDocument.type == document_type)
        
        # 添加排序和分页
        stmt = stmt.order_by(BaseDocument.updated_at.desc()).offset(skip).limit(limit)
        
        # 执行查询
        result = await self.db.execute(stmt)
        documents = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(documents), total
    
    async def get_public_documents(
        self, 
        document_type: Optional[DocumentType] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> tuple[List[BaseDocument], int]:
        """获取公开文档列表"""
        # 构建查询条件
        stmt = select(BaseDocument).where(BaseDocument.is_public == True)
        count_stmt = select(count(BaseDocument.id)).where(BaseDocument.is_public == True)
        
        if document_type:
            stmt = stmt.where(BaseDocument.type == document_type)
            count_stmt = count_stmt.where(BaseDocument.type == document_type)
        
        # 添加排序和分页
        stmt = stmt.order_by(BaseDocument.updated_at.desc()).offset(skip).limit(limit)
        
        # 执行查询
        result = await self.db.execute(stmt)
        documents = result.scalars().all()
        
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar()
        
        return list(documents), total
    
    async def get_user_document_count(self, user_id: str) -> int:
        """获取用户文档总数"""
        stmt = select(count(BaseDocument.id)).where(BaseDocument.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar() or 0 