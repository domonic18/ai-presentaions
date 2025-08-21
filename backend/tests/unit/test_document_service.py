"""
基础文档服务单元测试
"""

import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime

from app.services.document import BaseDocumentService
from app.schemas.document import BaseDocumentCreate, BaseDocumentUpdate
from app.models.document import DocumentType
from app.models import BaseDocument


@pytest.mark.unit
@pytest.mark.documents
class TestBaseDocumentService:
    """基础文档服务单元测试"""
    
    @pytest.fixture
    def mock_db(self):
        """模拟数据库会话"""
        return AsyncMock()
    
    @pytest.fixture
    def mock_repository(self):
        """模拟文档仓库"""
        return AsyncMock()
    
    @pytest.fixture
    def document_service(self, mock_db, mock_repository):
        """文档服务实例"""
        service = BaseDocumentService(mock_db)
        service.repository = mock_repository
        return service
    
    @pytest.fixture
    def sample_document_data(self):
        """示例文档数据"""
        return BaseDocumentCreate(
            title="测试文档",
            type=DocumentType.DOCUMENT,
            document_type="document",
            is_public=False
        )
    
    @pytest.fixture
    def sample_document(self):
        """示例文档模型"""
        return BaseDocument(
            id="doc_test123",
            title="测试文档",
            type=DocumentType.DOCUMENT,
            user_id="user_123",
            document_type="document",
            is_public=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    async def test_create_document_success(self, document_service, mock_repository, sample_document_data, sample_document):
        """测试成功创建文档"""
        # Arrange
        user_id = "user_123"
        # 确保Mock返回真实的数据对象，而不是AsyncMock
        mock_repository.create_base_document = AsyncMock(return_value=sample_document)
        
        # Act
        result = await document_service.create_document(sample_document_data, user_id)
        
        # Assert
        assert result.id == "doc_test123"
        assert result.title == "测试文档"
        assert result.user_id == user_id
        mock_repository.create_base_document.assert_called_once_with(sample_document_data, user_id)
    
    async def test_get_document_by_id_success(self, document_service, mock_repository, sample_document):
        """测试成功获取文档详情"""
        # Arrange
        document_id = "doc_test123"
        user_id = "user_123"
        # 确保Mock返回真实的数据对象，而不是AsyncMock
        mock_repository.get_base_document_by_id = AsyncMock(return_value=sample_document)
        
        # Act
        result = await document_service.get_document_by_id(document_id, user_id)
        
        # Assert
        assert result.id == document_id
        assert result.title == "测试文档"
        mock_repository.get_base_document_by_id.assert_called_once_with(document_id)
    
    async def test_get_document_by_id_not_found(self, document_service, mock_repository):
        """测试文档不存在的情况"""
        # Arrange
        document_id = "doc_notfound"
        user_id = "user_123"
        mock_repository.get_base_document_by_id.return_value = None
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await document_service.get_document_by_id(document_id, user_id)
        
        # 检查异常类型和消息
        assert exc_info.value.status_code == 404
        assert "不存在" in str(exc_info.value.detail)
    
    async def test_get_document_access_denied(self, document_service, mock_repository):
        """测试无权访问文档的情况"""
        # Arrange
        document_id = "doc_private456"
        user_id = "user_123"
        
        # 创建其他用户的私有文档
        other_user_document = BaseDocument(
            id="doc_private456",
            title="私有文档",
            type=DocumentType.DOCUMENT,
            user_id="user_456",  # 不同的所有者
            document_type="document",
            is_public=False,  # 私有文档
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_repository.get_base_document_by_id.return_value = other_user_document
        
        # Act & Assert
        with pytest.raises(Exception) as exc_info:
            await document_service.get_document_by_id(document_id, user_id)
        
        # 检查异常类型和消息
        assert exc_info.value.status_code == 403
        assert "无权访问" in str(exc_info.value.detail)
    
    async def test_update_document_success(self, document_service, mock_repository, sample_document):
        """测试成功更新文档"""
        # Arrange
        document_id = "doc_test123"
        user_id = "user_123"
        update_data = BaseDocumentUpdate(
            title="更新后的标题",
            is_public=True
        )
        
        # 模拟获取到的文档
        mock_repository.get_base_document_by_id.return_value = sample_document
        
        # 模拟更新后的文档
        updated_document = BaseDocument(
            id=document_id,
            title="更新后的标题",
            type=DocumentType.DOCUMENT,
            user_id=user_id,
            document_type="document",
            is_public=True,
            created_at=sample_document.created_at,
            updated_at=datetime.now()
        )
        mock_repository.update_base_document.return_value = updated_document
        
        # Act
        result = await document_service.update_document(document_id, update_data, user_id)
        
        # Assert
        assert result.title == "更新后的标题"
        assert result.is_public == True
        mock_repository.get_base_document_by_id.assert_called_once_with(document_id)
        mock_repository.update_base_document.assert_called_once()
    
    async def test_delete_document_success(self, document_service, mock_repository, sample_document):
        """测试成功删除文档"""
        # Arrange
        document_id = "doc_test123"
        user_id = "user_123"
        mock_repository.get_base_document_by_id.return_value = sample_document
        mock_repository.delete_base_document.return_value = True
        
        # Act
        result = await document_service.delete_document(document_id, user_id)
        
        # Assert
        assert result is None  # delete_document方法返回None
        mock_repository.get_base_document_by_id.assert_called_once_with(document_id)
        mock_repository.delete_base_document.assert_called_once_with(document_id)
    
    async def test_get_user_documents_success(self, document_service, mock_repository):
        """测试成功获取用户文档列表"""
        # Arrange
        user_id = "user_123"
        skip = 0
        limit = 10
        
        # 模拟返回的文档列表
        mock_documents = [
            BaseDocument(
                id=f"doc_{i}",
                title=f"文档{i}",
                type=DocumentType.DOCUMENT,
                user_id=user_id,
                document_type="document",
                is_public=False,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ) for i in range(3)
        ]
        
        mock_repository.get_user_documents.return_value = (mock_documents, 3)
        
        # Act
        result = await document_service.list_documents(
            user_id=user_id,
            skip=skip,
            limit=limit
        )
        
        # Assert
        assert len(result.documents) == 3
        assert result.total == 3
        assert all(doc.user_id == user_id for doc in result.documents)
        mock_repository.get_user_documents.assert_called_once_with(
            user_id,
            None,
            skip,
            limit
        )
    
    async def test_get_public_documents_success(self, document_service, mock_repository):
        """测试成功获取公开文档列表"""
        # Arrange
        skip = 0
        limit = 10
        
        # 模拟返回的公开文档
        mock_documents = [
            BaseDocument(
                id=f"doc_public_{i}",
                title=f"公开文档{i}",
                type=DocumentType.DOCUMENT,
                user_id=f"user_{i}",
                document_type="document",
                is_public=True,
                created_at=datetime.now(),
                updated_at=datetime.now()
            ) for i in range(2)
        ]
        
        mock_repository.get_public_documents.return_value = (mock_documents, 2)
        
        # Act - 使用list_documents方法，传入None作为user_id来获取公开文档
        result = await document_service.list_documents(
            user_id=None,  # 表示获取公开文档
            skip=skip,
            limit=limit
        )
        
        # Assert
        assert len(result.documents) == 2
        assert result.total == 2
        assert all(doc.is_public for doc in result.documents)
        # 注意：这里需要根据实际实现调整调用参数 