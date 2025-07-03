"""
基础文档业务逻辑层
"""

from typing import List, Optional
# from uuid import UUID  # 不再需要UUID类型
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
from app.core.logging import get_logger

logger = get_logger(__name__)


class BaseDocumentService:
    """基础文档服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = BaseDocumentRepository(db)
    
    async def create_document(
        self, 
        create_data: BaseDocumentCreate, 
        user_id: str
    ) -> BaseDocumentResponse:
        """创建基础文档"""
        try:
            document = await self.repository.create_base_document(create_data, user_id)
            
            logger.user_action(
                action="创建文档",
                user_id=user_id,
                details={"document_id": document.id, "title": document.title}
            )
            
            return BaseDocumentResponse.model_validate(document)
            
        except Exception as e:
            logger.error(
                message="创建文档失败",
                extra_data={"title": create_data.title},
                user_id=user_id,
                operation="document_create_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="创建文档失败"
            )
    
    async def get_document_by_id(
        self, 
        document_id: str, 
        user_id: str
    ) -> BaseDocumentResponse:
        """获取文档详情"""
        try:
            document = await self.repository.get_base_document_by_id(document_id)
            
            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="文档不存在"
                )
            
            # 检查权限：文档所有者或公开文档
            if document.user_id != user_id and not document.is_public:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权限访问此文档"
                )
            
            return BaseDocumentResponse.model_validate(document)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(
                message="获取文档失败",
                extra_data={"document_id": document_id},
                user_id=user_id,
                operation="get_document_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取文档失败"
            )
    
    async def update_document(
        self, 
        document_id: str, 
        update_data: BaseDocumentUpdate, 
        user_id: str
    ) -> BaseDocumentResponse:
        """更新文档"""
        try:
            # 检查文档是否存在和权限
            document = await self.repository.get_base_document_by_id(document_id)
            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="文档不存在"
                )
            
            if document.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权限修改此文档"
                )
            
            # 更新文档
            updated_document = await self.repository.update_base_document(
                document_id, update_data
            )
            
            logger.user_action(
                action="更新文档",
                user_id=user_id,
                details={"document_id": document_id}
            )
            
            return BaseDocumentResponse.model_validate(updated_document)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(
                message="更新文档失败",
                extra_data={"document_id": document_id},
                user_id=user_id,
                operation="update_document_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="更新文档失败"
            )
    
    async def delete_document(self, document_id: str, user_id: str) -> bool:
        """删除文档"""
        try:
            # 检查文档是否存在和权限
            document = await self.repository.get_base_document_by_id(document_id)
            if not document:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="文档不存在"
                )
            
            if document.user_id != user_id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="无权限删除此文档"
                )
            
            # 删除文档
            success = await self.repository.delete_base_document(document_id)
            
            if success:
                logger.user_action(
                    action="删除文档",
                    user_id=user_id,
                    details={"document_id": document_id}
                )
            
            return success
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(
                message="删除文档失败",
                extra_data={"document_id": document_id},
                user_id=user_id,
                operation="delete_document_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="删除文档失败"
            )
    
    async def get_user_documents(
        self, 
        user_id: str,
        document_type: Optional[DocumentType] = None,
        skip: int = 0,
        limit: int = 10
    ) -> tuple[List[BaseDocumentResponse], int]:
        """获取用户文档列表"""
        try:
            documents, total = await self.repository.get_user_documents(
                user_id, document_type, skip, limit
            )
            
            return [
                BaseDocumentResponse.model_validate(doc) for doc in documents
            ], total
            
        except Exception as e:
            logger.error(
                message="获取用户文档失败",
                user_id=user_id,
                operation="get_user_documents_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取文档列表失败"
            )
    
    async def get_public_documents(
        self,
        document_type: Optional[DocumentType] = None,
        skip: int = 0,
        limit: int = 10
    ) -> tuple[List[BaseDocumentResponse], int]:
        """获取公开文档列表"""
        try:
            documents, total = await self.repository.get_public_documents(
                document_type, skip, limit
            )
            
            return [
                BaseDocumentResponse.model_validate(doc) for doc in documents
            ], total
            
        except Exception as e:
            logger.error(
                message="获取公开文档失败",
                operation="get_public_documents_error",
                exception=e
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="获取公开文档失败"
            )
    
    async def get_user_document_count(self, user_id: str) -> int:
        """获取用户文档总数"""
        try:
            return await self.repository.get_user_document_count(user_id)
        except Exception as e:
            logger.error(
                message="获取用户文档数量失败",
                user_id=user_id,
                operation="get_document_count_error",
                exception=e
            )
            return 0 