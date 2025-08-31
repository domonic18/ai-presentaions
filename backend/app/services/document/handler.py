"""
文档处理器 - 处理文档相关的请求处理、日志记录和错误处理
采用薄路由、重服务的架构设计
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.document import (
    BaseDocumentCreate,
    BaseDocumentUpdate,
    BaseDocumentResponse
)
from app.services.document.service import BaseDocumentService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper


class DocumentHandler:
    """文档处理器 - 处理文档相关的请求处理、日志记录和错误处理"""
    
    def __init__(self, db: AsyncSession):
        """
        初始化处理器
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.document_service = BaseDocumentService(db)
    
    async def handle_get_documents(
        self,
        user_id: str,
        skip: int = 0,
        limit: int = 10,
        document_type: Optional[str] = None,
        search: Optional[str] = None,
        is_public: Optional[bool] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取文档列表请求
        
        Args:
            user_id: 用户ID
            skip: 跳过的文档数量
            limit: 返回的文档数量
            document_type: 文档类型过滤
            search: 搜索关键词
            is_public: 是否只显示公开文档
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 文档列表结果
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取文档列表",
                user_id=user_id,
                request=request,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type,
                    "search": search,
                    "is_public": is_public
                }
            )
            
            # 将字符串类型转换为枚举类型
            doc_type_enum = None
            if document_type:
                from app.models.document import DocumentType
                doc_type_enum = DocumentType(document_type)
            
            # 调用服务层获取文档
            documents, total = await self.document_service.get_user_documents(
                user_id=user_id,
                document_type=doc_type_enum,
                skip=skip,
                limit=limit
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取文档列表",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={
                    "total": total,
                    "returned": len(documents),
                    "skip": skip,
                    "limit": limit
                }
            )
            
            return {
                "items": documents,
                "total": total,
                "skip": skip,
                "limit": limit,
                "has_next": skip + limit < total,
                "has_prev": skip > 0
            }
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取文档列表",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type
                }
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取文档列表",
                user_id=user_id,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type
                },
                start_time=start_time
            )
    
    async def handle_create_document(
        self,
        create_data: BaseDocumentCreate,
        user_id: str,
        request: Optional[Request] = None
    ) -> BaseDocumentResponse:
        """
        处理创建文档请求
        
        Args:
            create_data: 文档创建数据
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            BaseDocumentResponse: 创建的文档
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="创建文档",
                user_id=user_id,
                request=request,
                extra_data={"title": create_data.title}
            )
            
            # 调用服务层创建文档
            document = await self.document_service.create_document(create_data, user_id)
            
            # 记录用户行为
            LoggerHelper.log_user_action(
                action="创建文档",
                user_id=user_id,
                details={"document_id": document.id, "title": document.title},
                request=request
            )
            
            # 记录数据操作
            LoggerHelper.log_data_operation(
                operation="create",
                entity_type="document",
                entity_id=document.id,
                user_id=user_id,
                extra_data={"title": document.title}
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="创建文档",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"document_id": document.id, "title": document.title}
            )
            
            return document
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="创建文档",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"title": create_data.title}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="创建文档",
                user_id=user_id,
                extra_data={"title": create_data.title},
                start_time=start_time
            )
    
    async def handle_get_document_by_id(
        self,
        document_id: str,
        user_id: str,
        request: Optional[Request] = None
    ) -> BaseDocumentResponse:
        """
        处理获取文档详情请求
        
        Args:
            document_id: 文档ID
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            BaseDocumentResponse: 文档详情
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取文档详情",
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            # 调用服务层获取文档详情
            document = await self.document_service.get_document_by_id(document_id, user_id)
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取文档详情",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"document_id": document.id, "title": document.title}
            )
            
            return document
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取文档详情",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取文档详情",
                user_id=user_id,
                extra_data={"document_id": document_id},
                start_time=start_time
            )
    
    async def handle_update_document(
        self,
        document_id: str,
        update_data: BaseDocumentUpdate,
        user_id: str,
        request: Optional[Request] = None
    ) -> BaseDocumentResponse:
        """
        处理更新文档请求
        
        Args:
            document_id: 文档ID
            update_data: 文档更新数据
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            BaseDocumentResponse: 更新后的文档
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="更新文档",
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            # 调用服务层更新文档
            document = await self.document_service.update_document(document_id, update_data, user_id)
            
            # 记录用户行为
            LoggerHelper.log_user_action(
                action="更新文档",
                user_id=user_id,
                details={"document_id": document_id},
                request=request
            )
            
            # 记录数据操作
            LoggerHelper.log_data_operation(
                operation="update",
                entity_type="document",
                entity_id=document_id,
                user_id=user_id,
                extra_data={"title": document.title}
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="更新文档",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"document_id": document_id}
            )
            
            return document
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="更新文档",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="更新文档",
                user_id=user_id,
                extra_data={"document_id": document_id},
                start_time=start_time
            )
    
    async def handle_delete_document(
        self,
        document_id: str,
        user_id: str,
        request: Optional[Request] = None
    ) -> bool:
        """
        处理删除文档请求
        
        Args:
            document_id: 文档ID
            user_id: 用户ID
            request: FastAPI请求对象
            
        Returns:
            bool: 删除是否成功
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="删除文档",
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            # 调用服务层删除文档
            success = await self.document_service.delete_document(document_id, user_id)
            
            if success:
                # 记录用户行为
                LoggerHelper.log_user_action(
                    action="删除文档",
                    user_id=user_id,
                    details={"document_id": document_id},
                    request=request
                )
                
                # 记录数据操作
                LoggerHelper.log_data_operation(
                    operation="delete",
                    entity_type="document",
                    entity_id=document_id,
                    user_id=user_id
                )
                
                # 记录API成功响应
                LoggerHelper.log_api_success(
                    operation="删除文档",
                    start_time=start_time,
                    user_id=user_id,
                    request=request,
                    result_data={"document_id": document_id}
                )
            
            return success
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="删除文档",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=request,
                extra_data={"document_id": document_id}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="删除文档",
                user_id=user_id,
                extra_data={"document_id": document_id},
                start_time=start_time
            )
    
    async def handle_get_public_documents(
        self,
        skip: int = 0,
        limit: int = 10,
        document_type: Optional[str] = None,
        search: Optional[str] = None,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取公开文档列表请求
        
        Args:
            skip: 跳过的文档数量
            limit: 返回的文档数量
            document_type: 文档类型过滤
            search: 搜索关键词
            request: FastAPI请求对象
            
        Returns:
            Dict[str, Any]: 公开文档列表结果
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取公开文档列表",
                request=request,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type,
                    "search": search
                }
            )
            
            # 将字符串类型转换为枚举类型
            doc_type_enum = None
            if document_type:
                from app.models.document import DocumentType
                doc_type_enum = DocumentType(document_type)
            
            # 调用服务层获取公开文档
            documents, total = await self.document_service.get_public_documents(
                document_type=doc_type_enum,
                skip=skip,
                limit=limit
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取公开文档列表",
                start_time=start_time,
                request=request,
                result_data={
                    "total": total,
                    "returned": len(documents),
                    "skip": skip,
                    "limit": limit
                }
            )
            
            return {
                "items": documents,
                "total": total,
                "skip": skip,
                "limit": limit,
                "has_next": skip + limit < total,
                "has_prev": skip > 0
            }
            
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取公开文档列表",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type
                }
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取公开文档列表",
                user_id=None,
                extra_data={
                    "skip": skip,
                    "limit": limit,
                    "document_type": document_type
                },
                start_time=start_time
            )