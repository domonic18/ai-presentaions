"""
图片存储层单元测试
测试存储抽象层和COS存储适配器
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime
from typing import Dict, Any

from app.services.image.storage.base_storage import (
    BaseStorage, 
    UploadResult, 
    DownloadResult, 
    StorageError
)
from app.services.image.storage.cos_storage import COSStorage


@pytest.mark.unit
@pytest.mark.image_storage
class TestBaseStorage:
    """存储抽象基类测试"""
    
    def test_upload_result_creation(self):
        """测试上传结果数据类创建"""
        result = UploadResult(
            key="test/image.jpg",
            url="https://example.com/image.jpg",
            size=1024,
            mime_type="image/jpeg",
            bucket="test-bucket",
            region="ap-shanghai",
            etag="abc123",
            uploaded_at=datetime.now()
        )
        
        assert result.key == "test/image.jpg"
        assert result.url == "https://example.com/image.jpg"
        assert result.size == 1024
        assert result.mime_type == "image/jpeg"
        assert result.bucket == "test-bucket"
        assert result.region == "ap-shanghai"
        assert result.etag == "abc123"
        assert isinstance(result.uploaded_at, datetime)
    
    def test_download_result_creation(self):
        """测试下载结果数据类创建"""
        test_data = b"test image data"
        result = DownloadResult(
            data=test_data,
            size=len(test_data),
            mime_type="image/jpeg",
            last_modified=datetime.now(),
            etag="abc123"
        )
        
        assert result.data == test_data
        assert result.size == len(test_data)
        assert result.mime_type == "image/jpeg"
        assert isinstance(result.last_modified, datetime)
        assert result.etag == "abc123"
    
    def test_storage_error_creation(self):
        """测试存储异常创建"""
        error = StorageError("测试错误", "TEST_ERROR", {"key": "test"})
        
        assert str(error) == "[TEST_ERROR] 测试错误"
        assert error.message == "测试错误"
        assert error.code == "TEST_ERROR"
        assert error.details == {"key": "test"}
    
    def test_storage_error_without_code(self):
        """测试无错误码的存储异常"""
        error = StorageError("测试错误")
        
        assert str(error) == "测试错误"
        assert error.message == "测试错误"
        assert error.code is None
        assert error.details == {}


@pytest.mark.unit
@pytest.mark.image_storage
class TestCOSStorage:
    """COS存储适配器测试"""
    
    @pytest.fixture
    def mock_config(self):
        """模拟配置"""
        config = Mock()
        config.cos_secret_id = "test_secret_id"
        config.cos_secret_key = "test_secret_key"
        config.cos_bucket = "test-bucket"
        config.cos_region = "ap-shanghai"
        return config
    
    @pytest.fixture
    def mock_cos_client(self):
        """模拟COS客户端"""
        client = Mock()
        client.put_object.return_value = {"ETag": "\"abc123\""}
        client.get_object.return_value = {
            "Body": Mock(read=lambda: b"test data"),
            "ContentType": "image/jpeg",
            "LastModified": datetime.now(),
            "ETag": "\"abc123\""
        }
        client.delete_object.return_value = {}
        client.head_object.return_value = {
            "ContentType": "image/jpeg",
            "ContentLength": 1024,
            "ETag": "\"abc123\"",
            "LastModified": datetime.now(),
            "Metadata": {"user_id": "test_user"}
        }
        client.get_presigned_download_url.return_value = "https://presigned-url.com/download"
        client.get_presigned_upload_url.return_value = "https://presigned-url.com/upload"
        return client
    
    @patch('app.services.image.storage.cos_storage.settings')
    def test_init_with_valid_config(self, mock_settings, mock_config):
        """测试有效配置的初始化"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('qcloud_cos.CosConfig'), \
             patch('qcloud_cos.CosS3Client'):
            storage = COSStorage()
            assert storage.config == mock_settings
    
    @patch('app.services.image.storage.cos_storage.settings')
    def test_init_with_invalid_config(self, mock_settings):
        """测试无效配置的初始化"""
        mock_settings.cos_secret_id = None
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with pytest.raises(StorageError) as exc_info:
            COSStorage()
        
        assert "COS配置不完整" in str(exc_info.value)
        assert exc_info.value.code == "CONFIG_ERROR"
    
    @patch('app.services.image.storage.cos_storage.settings')
    def test_init_without_sdk(self, mock_settings, mock_config):
        """测试无SDK环境的初始化"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('qcloud_cos.CosConfig', side_effect=ImportError):
            storage = COSStorage()
            assert storage._client is None
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_upload_success(self, mock_settings, mock_config, mock_cos_client):
        """测试成功上传"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            test_data = b"test image data"
            result = await storage.upload(test_data, "test/image.jpg", "image/jpeg")
            
            assert isinstance(result, UploadResult)
            assert result.key == "test/image.jpg"
            assert result.size == len(test_data)
            assert result.mime_type == "image/jpeg"
            assert result.bucket == "test-bucket"
            assert result.region == "ap-shanghai"
            assert result.etag == "abc123"
            
            mock_cos_client.put_object.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_upload_without_client(self, mock_settings, mock_config):
        """测试无客户端的上传"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig', side_effect=ImportError):
            storage = COSStorage()
            
            with pytest.raises(StorageError) as exc_info:
                await storage.upload(b"test", "test.jpg", "image/jpeg")
            
            assert "COS客户端未初始化" in str(exc_info.value)
            assert exc_info.value.code == "CLIENT_ERROR"
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_download_success(self, mock_settings, mock_config, mock_cos_client):
        """测试成功下载"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            result = await storage.download("test/image.jpg")
            
            assert isinstance(result, DownloadResult)
            assert result.data == b"test data"
            assert result.size == len(b"test data")
            assert result.mime_type == "image/jpeg"
            assert result.etag == "abc123"
            
            mock_cos_client.get_object.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_delete_success(self, mock_settings, mock_config, mock_cos_client):
        """测试成功删除"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            result = await storage.delete("test/image.jpg")
            
            assert result is True
            mock_cos_client.delete_object.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_generate_download_url(self, mock_settings, mock_config, mock_cos_client):
        """测试生成下载URL"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            url = await storage.generate_url("test/image.jpg", 3600, "get")
            
            assert url == "https://presigned-url.com/download"
            mock_cos_client.get_presigned_download_url.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_generate_upload_url(self, mock_settings, mock_config, mock_cos_client):
        """测试生成上传URL"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            url = await storage.generate_url("test/image.jpg", 3600, "put")
            
            assert url == "https://presigned-url.com/upload"
            mock_cos_client.get_presigned_upload_url.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_generate_url_invalid_operation(self, mock_settings, mock_config, mock_cos_client):
        """测试生成URL时使用无效操作"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            with pytest.raises(StorageError) as exc_info:
                await storage.generate_url("test/image.jpg", 3600, "invalid")
            
            assert "不支持的操作类型" in str(exc_info.value)
            assert exc_info.value.code == "INVALID_OPERATION"
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_exists_true(self, mock_settings, mock_config, mock_cos_client):
        """测试文件存在检查 - 存在"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            exists = await storage.exists("test/image.jpg")
            
            assert exists is True
            mock_cos_client.head_object.assert_called_once()
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_exists_false(self, mock_settings, mock_config, mock_cos_client):
        """测试文件存在检查 - 不存在"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        mock_cos_client.head_object.side_effect = Exception("Not found")
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            exists = await storage.exists("test/nonexistent.jpg")
            
            assert exists is False
    
    @pytest.mark.asyncio
    @patch('app.services.image.storage.cos_storage.settings')
    async def test_get_metadata_success(self, mock_settings, mock_config, mock_cos_client):
        """测试成功获取元数据"""
        mock_settings.cos_secret_id = "test_id"
        mock_settings.cos_secret_key = "test_key"
        mock_settings.cos_bucket = "test-bucket"
        mock_settings.cos_region = "ap-shanghai"
        
        with patch('app.services.image.storage.cos_storage.CosConfig'), \
             patch('app.services.image.storage.cos_storage.CosS3Client', return_value=mock_cos_client):
            
            storage = COSStorage()
            storage._client = mock_cos_client
            
            metadata = await storage.get_metadata("test/image.jpg")
            
            assert metadata["content_type"] == "image/jpeg"
            assert metadata["content_length"] == 1024
            assert metadata["etag"] == "abc123"
            assert metadata["metadata"] == {"user_id": "test_user"}
            
            mock_cos_client.head_object.assert_called_once()