"""
收藏文档服务单元测试
"""

import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException

from app.models import BaseDocument, FavoriteDocument, DocumentType
from app.schemas.favorite import (
    FavoriteDocumentCreate, 
    FavoriteDocumentResponse, 
    FavoriteDocumentListResponse
)
from app.services.favorite import FavoriteDocumentService


@pytest.mark.unit
@pytest.mark.favorites
class TestFavoriteDocumentService:
    """收藏文档服务测试类"""
    
    @pytest.fixture
    def mock_db(self):
        """模拟数据库会话"""
        return AsyncMock(spec=AsyncSession)
    
    @pytest.fixture
    def mock_repository(self):
        """模拟收藏仓储层"""
        return AsyncMock()
    
    @pytest.fixture
    def mock_document_repository(self):
        """模拟文档仓储层"""
        return AsyncMock()
    
    @pytest.fixture
    def favorite_service(self, mock_db, mock_repository, mock_document_repository):
        """创建收藏服务实例"""
        service = FavoriteDocumentService(mock_db)
        service.repository = mock_repository
        service.document_repository = mock_document_repository
        return service
    
    @pytest.fixture
    def sample_document(self):
        """示例文档数据"""
        return BaseDocument(
            id="doc_test123",
            title="测试文档",
            type=DocumentType.DOCUMENT,
            user_id="user_456",
            document_type="document",
            is_public=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    @pytest.fixture
    def sample_favorite(self):
        """示例收藏数据"""
        return FavoriteDocument(
            id="fav_test123",
            document_id="doc_test123",
            user_id="user_123",
            created_at=datetime.now()
        )
    
    async def test_add_favorite_success(self, favorite_service, mock_repository, mock_document_repository, sample_document, sample_favorite):
        """测试成功添加收藏"""
        # Arrange
        user_id = "user_123"
        create_data = FavoriteDocumentCreate(document_id="doc_test123")
        
        # 模拟文档存在且可访问
        mock_document_repository.get_base_document_by_id.return_value = sample_document
        
        # 模拟创建收藏成功
        mock_repository.add_favorite_document.return_value = sample_favorite
        
        # Act
        result = await favorite_service.add_favorite(create_data, user_id)
        
        # Assert
        assert result.id == "fav_test123"
        assert result.user_id == user_id
        assert result.document_id == "doc_test123"
        
        mock_document_repository.get_base_document_by_id.assert_called_once_with("doc_test123")
        mock_repository.add_favorite_document.assert_called_once_with(create_data, user_id)
    
    async def test_add_favorite_document_not_found(self, favorite_service, mock_document_repository):
        """测试收藏不存在的文档"""
        # Arrange
        user_id = "user_123"
        create_data = FavoriteDocumentCreate(document_id="doc_notfound")
        
        # 模拟文档不存在
        mock_document_repository.get_base_document_by_id.return_value = None
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.add_favorite(create_data, user_id)
        
        assert exc_info.value.status_code == 404
        assert "不存在" in exc_info.value.detail
    
    async def test_add_favorite_no_access_permission(self, favorite_service, mock_document_repository):
        """测试收藏无权访问的文档"""
        # Arrange
        user_id = "user_123"
        create_data = FavoriteDocumentCreate(document_id="doc_private456")
        
        # 创建其他用户的私有文档
        private_document = BaseDocument(
            id="doc_private456",
            title="私有文档",
            type=DocumentType.DOCUMENT,
            user_id="user_456",  # 不同的所有者
            document_type="document",
            is_public=False,  # 私有文档
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        mock_document_repository.get_base_document_by_id.return_value = private_document
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.add_favorite(create_data, user_id)
        
        assert exc_info.value.status_code == 403
        assert "无权收藏" in exc_info.value.detail
    
    async def test_remove_favorite_success(self, favorite_service, mock_repository):
        """测试成功取消收藏"""
        # Arrange
        user_id = "user_123"
        document_id = "doc_test123"
        
        # 模拟取消收藏成功
        mock_repository.remove_favorite_document.return_value = True
        
        # Act
        result = await favorite_service.remove_favorite(document_id, user_id)
        
        # Assert
        assert result == True
        mock_repository.remove_favorite_document.assert_called_once_with(document_id, user_id)
    
    async def test_remove_favorite_not_found(self, favorite_service, mock_repository):
        """测试取消不存在的收藏"""
        # Arrange
        user_id = "user_123"
        document_id = "doc_test123"
        
        # 模拟收藏记录不存在
        mock_repository.remove_favorite_document.return_value = False
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.remove_favorite(document_id, user_id)
        
        assert exc_info.value.status_code == 404
        assert "不存在" in exc_info.value.detail
    
    async def test_check_favorite_status_true(self, favorite_service, mock_repository, sample_favorite):
        """测试检查收藏状态 - 已收藏"""
        # Arrange
        user_id = "user_123"
        document_id = "doc_test123"
        
        # 模拟文档已被收藏
        mock_repository.is_document_favorited.return_value = sample_favorite
        
        # Act
        result = await favorite_service.check_favorite_status(document_id, user_id)
        
        # Assert
        assert result == True
        mock_repository.is_document_favorited.assert_called_once_with(document_id, user_id)
    
    async def test_check_favorite_status_false(self, favorite_service, mock_repository):
        """测试检查收藏状态 - 未收藏"""
        # Arrange
        user_id = "user_123"
        document_id = "doc_test123"
        
        # 模拟文档未被收藏
        mock_repository.is_document_favorited.return_value = None
        
        # Act
        result = await favorite_service.check_favorite_status(document_id, user_id)
        
        # Assert
        assert result == False
        mock_repository.is_document_favorited.assert_called_once_with(document_id, user_id)
    
    async def test_get_user_favorites_success(self, favorite_service, mock_repository, sample_favorite):
        """测试获取用户收藏列表"""
        # Arrange
        user_id = "user_123"
        skip, limit = 0, 10
        
        # 模拟返回收藏列表
        mock_repository.get_user_favorite_documents.return_value = ([sample_favorite], 1)
        
        # Act
        result = await favorite_service.get_user_favorites(user_id, skip, limit)
        
        # Assert
        assert isinstance(result, FavoriteDocumentListResponse)
        assert len(result.favorites) == 1
        assert result.total == 1
        assert result.favorites[0].id == "fav_test123"
        
        mock_repository.get_user_favorite_documents.assert_called_once_with(user_id, skip, limit)
    
    async def test_get_user_favorites_empty(self, favorite_service, mock_repository):
        """测试获取空收藏列表"""
        # Arrange
        user_id = "user_123"
        skip, limit = 0, 10
        
        # 模拟返回空列表
        mock_repository.get_user_favorite_documents.return_value = ([], 0)
        
        # Act
        result = await favorite_service.get_user_favorites(user_id, skip, limit)
        
        # Assert
        assert isinstance(result, FavoriteDocumentListResponse)
        assert len(result.favorites) == 0
        assert result.total == 0
    
    async def test_get_user_favorite_count_success(self, favorite_service, mock_repository):
        """测试获取用户收藏总数"""
        # Arrange
        user_id = "user_123"
        expected_count = 5
        
        # 模拟返回收藏总数
        mock_repository.get_user_favorite_count.return_value = expected_count
        
        # Act
        result = await favorite_service.get_user_favorite_count(user_id)
        
        # Assert
        assert result == expected_count
        mock_repository.get_user_favorite_count.assert_called_once_with(user_id)
    
    async def test_get_document_favorite_count_success(self, favorite_service, mock_repository):
        """测试获取文档被收藏次数"""
        # Arrange
        document_id = "doc_test123"
        expected_count = 3
        
        # 模拟返回收藏次数
        mock_repository.get_document_favorite_count.return_value = expected_count
        
        # Act
        result = await favorite_service.get_document_favorite_count(document_id)
        
        # Assert
        assert result == expected_count
        mock_repository.get_document_favorite_count.assert_called_once_with(document_id)
    
    async def test_add_favorite_repository_error(self, favorite_service, mock_repository, mock_document_repository, sample_document):
        """测试添加收藏时数据库异常"""
        # Arrange
        user_id = "user_123"
        create_data = FavoriteDocumentCreate(document_id="doc_test123")
        
        # 模拟文档存在
        mock_document_repository.get_base_document_by_id.return_value = sample_document
        
        # 模拟数据库异常
        mock_repository.add_favorite_document.side_effect = Exception("数据库错误")
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.add_favorite(create_data, user_id)
        
        assert exc_info.value.status_code == 500
        assert "添加收藏失败" in exc_info.value.detail
    
    async def test_remove_favorite_repository_error(self, favorite_service, mock_repository):
        """测试移除收藏时数据库异常"""
        # Arrange
        user_id = "user_123"
        document_id = "doc_test123"
        
        # 模拟数据库异常
        mock_repository.remove_favorite_document.side_effect = Exception("数据库错误")
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.remove_favorite(document_id, user_id)
        
        assert exc_info.value.status_code == 500
        assert "移除收藏失败" in exc_info.value.detail
    
    async def test_get_user_favorites_repository_error(self, favorite_service, mock_repository):
        """测试获取收藏列表时数据库异常"""
        # Arrange
        user_id = "user_123"
        
        # 模拟数据库异常
        mock_repository.get_user_favorite_documents.side_effect = Exception("数据库错误")
        
        # Act & Assert
        with pytest.raises(HTTPException) as exc_info:
            await favorite_service.get_user_favorites(user_id)
        
        assert exc_info.value.status_code == 500
        assert "获取收藏列表失败" in exc_info.value.detail 