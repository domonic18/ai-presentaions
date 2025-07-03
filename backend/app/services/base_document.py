"""
基础文档业务逻辑层
"""

from typing import List, Optional
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import BaseDocument, DocumentType
from app.repositories.base_document import BaseDocumentRepository
from app.schemas.base_document import (
    BaseDocumentCreate, 
    BaseDocumentUpdate, 
    BaseDocumentResponse,
    BaseDocumentListResponse
)


class BaseDocumentService:
    """基础文档服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = BaseDocumentRepository(db)
    
    async def create_document(
        self, 
        create_data: BaseDocumentCreate, 
        user_id: UUID
    ) -> BaseDocumentResponse:
        """创建基础文档"""
        try:
            document = await self.repository.create_base_document(create_data, user_id)
            return BaseDocumentResponse.model_validate(document)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"创建文档失败: {str(e)}"
            )
    
    async def get_document_by_id(
        self, 
        document_id: str, 
        user_id: Optional[UUID] = None
    ) -> BaseDocumentResponse:
        """根据ID获取文档"""
        document = await self.repository.get_base_document_by_id(document_id)
        
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文档不存在"
            )
        
        # 检查访问权限
        if not document.is_public and user_id != document.user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问该文档"
            )
        
        return BaseDocumentResponse.model_validate(document)
    
    async def update_document(
        self, 
        document_id: str, 
        update_data: BaseDocumentUpdate, 
        user_id: UUID
    ) -> BaseDocumentResponse:
        """更新文档"""
        # 检查文档是否存在及权限
        document = await self.repository.get_base_document_by_id(document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文档不存在"
            )
        
        if document.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改该文档"
            )
        
        # 更新文档
        try:
            updated_document = await self.repository.update_base_document(
                document_id, update_data
            )
            if not updated_document:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="更新文档失败"
                )
            
            return BaseDocumentResponse.model_validate(updated_document)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"更新文档失败: {str(e)}"
            )
    
    async def delete_document(self, document_id: str, user_id: UUID) -> bool:
        """删除文档"""
        # 检查文档是否存在及权限
        document = await self.repository.get_base_document_by_id(document_id)
        if not document:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文档不存在"
            )
        
        if document.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除该文档"
            )
        
        # 删除文档
        try:
            success = await self.repository.delete_base_document(document_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="删除文档失败"
                )
            return True
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"删除文档失败: {str(e)}"
            )
    
    async def get_user_documents(
        self, 
        user_id: UUID,
        document_type: Optional[DocumentType] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> BaseDocumentListResponse:
        """获取用户的文档列表"""
        try:
            documents, total = await self.repository.get_user_documents(
                user_id, document_type, skip, limit
            )
            
            document_responses = [
                BaseDocumentResponse.model_validate(doc) for doc in documents
            ]
            
            return BaseDocumentListResponse(
                documents=document_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取文档列表失败: {str(e)}"
            )
    
    async def get_public_documents(
        self,
        document_type: Optional[DocumentType] = None,
        skip: int = 0, 
        limit: int = 10
    ) -> BaseDocumentListResponse:
        """获取公开文档列表"""
        try:
            documents, total = await self.repository.get_public_documents(
                document_type, skip, limit
            )
            
            document_responses = [
                BaseDocumentResponse.model_validate(doc) for doc in documents
            ]
            
            return BaseDocumentListResponse(
                documents=document_responses,
                total=total
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取公开文档列表失败: {str(e)}"
            )
    
    async def get_user_document_count(self, user_id: UUID) -> int:
        """获取用户文档总数"""
        try:
            return await self.repository.get_user_document_count(user_id)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"获取文档统计失败: {str(e)}"
            ) 