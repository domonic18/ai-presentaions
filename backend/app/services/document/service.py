"""
文档业务逻辑服务
"""

from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.core.logging import get_logger
from app.models import BaseDocument, DocumentType
from app.schemas.document import (
    BaseDocumentCreate,
    BaseDocumentUpdate,
    BaseDocumentResponse,
    BaseDocumentListResponse,
)
from app.repositories.document import BaseDocumentRepository


logger = get_logger(__name__)


class BaseDocumentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = BaseDocumentRepository(db)

    async def create_document(self, create_data: BaseDocumentCreate, user_id: str) -> BaseDocumentResponse:
        try:
            doc = await self.repository.create_base_document(create_data, user_id)
            return BaseDocumentResponse.model_validate(doc)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="创建文档失败") from e

    async def get_document_by_id(self, document_id: str, user_id: str) -> Optional[BaseDocumentResponse]:
        doc = await self.repository.get_base_document_by_id(document_id)
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
        if doc.user_id != user_id and not doc.is_public:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权访问此文档")
        return BaseDocumentResponse.model_validate(doc)

    async def list_documents(
        self, user_id: Optional[str], skip: int = 0, limit: int = 20, document_type: Optional[DocumentType] = None
    ) -> BaseDocumentListResponse:
        try:
            if user_id:
                docs, total = await self.repository.get_user_documents(user_id, document_type, skip, limit)
            else:
                docs, total = await self.repository.get_public_documents(document_type, skip, limit)
            return BaseDocumentListResponse(
                documents=[BaseDocumentResponse.model_validate(d) for d in docs],
                total=total,
            )
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取文档列表失败") from e

    async def get_user_documents(
        self,
        *,
        user_id: str,
        document_type: Optional[DocumentType] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[BaseDocumentResponse], int]:
        """按用户查询文档列表，返回 (documents, total)。

        说明：为兼容现有 API 层用法，保持返回元组形式，由 API 统一封装为 BaseDocumentListResponse。
        """
        try:
            docs, total = await self.repository.get_user_documents(user_id, document_type, skip, limit)
            return [BaseDocumentResponse.model_validate(d) for d in docs], total
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取文档列表失败") from e

    async def get_public_documents(
        self,
        *,
        document_type: Optional[DocumentType] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[BaseDocumentResponse], int]:
        """查询公开文档列表，返回 (documents, total)。"""
        try:
            docs, total = await self.repository.get_public_documents(document_type, skip, limit)
            return [BaseDocumentResponse.model_validate(d) for d in docs], total
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="获取公开文档失败") from e

    async def update_document(self, document_id: str, update_data: BaseDocumentUpdate, user_id: str) -> BaseDocumentResponse:
        existing = await self.repository.get_base_document_by_id(document_id)
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
        if existing.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改此文档")
        try:
            doc = await self.repository.update_base_document(document_id, update_data)
            return BaseDocumentResponse.model_validate(doc)
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="更新文档失败") from e

    async def delete_document(self, document_id: str, user_id: str) -> None:
        existing = await self.repository.get_base_document_by_id(document_id)
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
        if existing.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除此文档")
        try:
            success = await self.repository.delete_base_document(document_id)
            if not success:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="文档不存在")
        except Exception as e:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="删除文档失败") from e


