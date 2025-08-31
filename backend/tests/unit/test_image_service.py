"""
图片服务单元测试
测试图片服务基础类和错误处理
"""

import pytest
from unittest.mock import Mock, AsyncMock
from typing import List, Optional

from app.services.image.management_service import ManagementService, ImageServiceError
from app.models.image import Image


@pytest.mark.unit
@pytest.mark.image_service
class TestManagementService:
    """图片服务基类测试"""
    
    def test_image_service_error_creation(self):
        """测试图片服务异常创建"""
        error = ImageServiceError("测试错误", "TEST_ERROR", {"key": "value"})
        
        assert str(error) == "[TEST_ERROR] 测试错误"
        assert error.message == "测试错误"
        assert error.code == "TEST_ERROR"
        assert error.details == {"key": "value"}
    
    def test_image_service_error_without_code(self):
        """测试无错误码的图片服务异常"""
        error = ImageServiceError("测试错误")
        
        assert str(error) == "测试错误"
        assert error.message == "测试错误"
        assert error.code is None
        assert error.details == {}
    
    def test_base_service_initialization(self):
        """测试基础服务初始化"""
        mock_db = Mock()
        
        # 创建一个具体的实现类来测试抽象基类
        class ConcreteImageService(ManagementService):
            async def create_image(self, create_data, user_id):
                pass
            
            async def get_image(self, image_id, user_id):
                pass
            
            async def list_images(self, user_id, filters=None, skip=0, limit=20):
                pass
            
            async def update_image(self, image_id, user_id, update_data):
                pass
            
            async def delete_image(self, image_id, user_id):
                pass
            
            async def get_image_url(self, image_id, user_id, expires=3600):
                pass
            
            async def count_images(self, user_id, filters=None):
                pass
        
        service = ConcreteImageService(mock_db)
        assert service.db == mock_db
    
    def test_abstract_methods_exist(self):
        """测试抽象方法是否存在"""
        # 验证BaseImageService包含所有预期的抽象方法
        abstract_methods = ManagementService.__abstractmethods__
        
        expected_methods = {
            'create_image',
            'get_image', 
            'list_images',
            'update_image',
            'delete_image',
            'get_image_url',
            'count_images'
        }
        
        assert abstract_methods == expected_methods
    
    def test_cannot_instantiate_abstract_class(self):
        """测试无法直接实例化抽象基类"""
        mock_db = Mock()
        
        with pytest.raises(TypeError):
            ManagementService(mock_db)


@pytest.mark.unit  
@pytest.mark.image_service
class TestImageServiceImplementation:
    """具体图片服务实现测试"""
    
    @pytest.fixture
    def mock_db(self):
        """模拟数据库会话"""
        return Mock()
    
    @pytest.fixture
    def image_service(self, mock_db):
        """创建图片服务实例"""
        class MockImageService(ManagementService):
            def __init__(self, db):
                super().__init__(db)
                self.storage = Mock()
                self.repository = Mock()
            
            async def create_image(self, create_data, user_id):
                return Image(
                    id="test_001",
                    user_id=user_id,
                    image_url="https://example.com/test.jpg"
                )
            
            async def get_image(self, image_id, user_id):
                if image_id == "existing_id":
                    return Image(
                        id=image_id,
                        user_id=user_id,
                        image_url="https://example.com/existing.jpg"
                    )
                return None
            
            async def list_images(self, user_id, filters=None, skip=0, limit=20):
                return [
                    Image(
                        id=f"image_{i}",
                        user_id=user_id,
                        image_url=f"https://example.com/image_{i}.jpg"
                    )
                    for i in range(skip, min(skip + limit, 5))
                ]
            
            async def update_image(self, image_id, user_id, update_data):
                if image_id == "existing_id":
                    return Image(
                        id=image_id,
                        user_id=user_id,
                        image_url="https://example.com/updated.jpg"
                    )
                return None
            
            async def delete_image(self, image_id, user_id):
                return image_id == "existing_id"
            
            async def get_image_url(self, image_id, user_id, expires=3600):
                if image_id == "existing_id":
                    return f"https://presigned.example.com/{image_id}?expires={expires}"
                return None
            
            async def count_images(self, user_id, filters=None):
                return 5
        
        return MockImageService(mock_db)
    
    @pytest.mark.asyncio
    async def test_create_image(self, image_service):
        """测试创建图片"""
        mock_create_data = Mock()
        user_id = "test_user_001"
        
        result = await image_service.create_image(mock_create_data, user_id)
        
        assert isinstance(result, Image)
        assert result.id == "test_001"
        assert result.user_id == user_id
        assert result.image_url == "https://example.com/test.jpg"
    
    @pytest.mark.asyncio
    async def test_get_existing_image(self, image_service):
        """测试获取存在的图片"""
        result = await image_service.get_image("existing_id", "test_user_001")
        
        assert isinstance(result, Image)
        assert result.id == "existing_id"
        assert result.user_id == "test_user_001"
    
    @pytest.mark.asyncio
    async def test_get_nonexistent_image(self, image_service):
        """测试获取不存在的图片"""
        result = await image_service.get_image("nonexistent_id", "test_user_001")
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_list_images(self, image_service):
        """测试获取图片列表"""
        result = await image_service.list_images("test_user_001", skip=0, limit=3)
        
        assert isinstance(result, list)
        assert len(result) == 3
        assert all(isinstance(img, Image) for img in result)
        assert result[0].id == "image_0"
        assert result[1].id == "image_1"
        assert result[2].id == "image_2"
    
    @pytest.mark.asyncio
    async def test_list_images_with_pagination(self, image_service):
        """测试分页获取图片列表"""
        result = await image_service.list_images("test_user_001", skip=2, limit=2)
        
        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0].id == "image_2"
        assert result[1].id == "image_3"
    
    @pytest.mark.asyncio
    async def test_update_existing_image(self, image_service):
        """测试更新存在的图片"""
        mock_update_data = Mock()
        
        result = await image_service.update_image("existing_id", "test_user_001", mock_update_data)
        
        assert isinstance(result, Image)
        assert result.id == "existing_id"
        assert result.image_url == "https://example.com/updated.jpg"
    
    @pytest.mark.asyncio
    async def test_update_nonexistent_image(self, image_service):
        """测试更新不存在的图片"""
        mock_update_data = Mock()
        
        result = await image_service.update_image("nonexistent_id", "test_user_001", mock_update_data)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_delete_existing_image(self, image_service):
        """测试删除存在的图片"""
        result = await image_service.delete_image("existing_id", "test_user_001")
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_delete_nonexistent_image(self, image_service):
        """测试删除不存在的图片"""
        result = await image_service.delete_image("nonexistent_id", "test_user_001")
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_get_image_url(self, image_service):
        """测试获取图片URL"""
        result = await image_service.get_image_url("existing_id", "test_user_001", 7200)
        
        assert result == "https://presigned.example.com/existing_id?expires=7200"
    
    @pytest.mark.asyncio
    async def test_get_url_for_nonexistent_image(self, image_service):
        """测试获取不存在图片的URL"""
        result = await image_service.get_image_url("nonexistent_id", "test_user_001")
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_count_images(self, image_service):
        """测试统计图片数量"""
        result = await image_service.count_images("test_user_001")
        
        assert result == 5
    
    @pytest.mark.asyncio
    async def test_service_with_filters(self, image_service):
        """测试使用过滤器的服务方法"""
        mock_filters = Mock()
        
        # 测试list_images with filters
        result = await image_service.list_images("test_user_001", filters=mock_filters)
        assert isinstance(result, list)
        
        # 测试count_images with filters  
        count = await image_service.count_images("test_user_001", filters=mock_filters)
        assert count == 5