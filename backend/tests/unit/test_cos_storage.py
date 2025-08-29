"""
腾讯云COS存储服务单元测试
遵循项目测试规范：快速执行，无外部依赖
"""

import pytest
import hashlib
from unittest.mock import MagicMock, patch, AsyncMock

from app.services.image.storage.cos_storage import COSStorage
from tests.utils.mock_utils import MockBuilder

@pytest.mark.unit
@pytest.mark.cos_storage
class TestCOSStorage:
    """COS存储服务单元测试类"""
    
    @patch("app.services.image.storage.cos_storage.get_cos_config")
    def test_cos_storage_initialization(self, mock_get_cos_config):
        """测试COS存储服务初始化"""
        # 设置mock配置
        mock_cos_config = MagicMock()
        mock_cos_config.secret_id = "test_secret_id"
        mock_cos_config.secret_key = "test_secret_key"
        mock_cos_config.bucket = "test-bucket"
        mock_cos_config.region = "test-region"
        mock_cos_config.scheme = "https"
        mock_cos_config.timeout = 60
        mock_cos_config.max_retries = 3
        mock_cos_config.url_expires = 3600
        mock_get_cos_config.return_value = mock_cos_config
        
        service = COSStorage()
        assert service is not None
        assert hasattr(service, 'config')
        assert hasattr(service, 'logger')
        
        # 验证配置是否正确加载
        assert service.config.secret_id == "test_secret_id"
        assert service.config.secret_key == "test_secret_key"
        assert service.config.bucket == "test-bucket"
        assert service.config.region == "test-region"
    
    @pytest.mark.asyncio
    @patch("app.services.image.storage.cos_storage.get_cos_config")
    @patch("qcloud_cos.CosS3Client")
    @patch("qcloud_cos.CosConfig")
    async def test_upload(self, mock_cos_config, mock_cos_client_class, mock_get_cos_config):
        """测试文件上传功能"""
        # 设置mock配置
        mock_cos_config_obj = MagicMock()
        mock_cos_config_obj.secret_id = "test_secret_id"
        mock_cos_config_obj.secret_key = "test_secret_key"
        mock_cos_config_obj.bucket = "test-bucket"
        mock_cos_config_obj.region = "test-region"
        mock_cos_config_obj.scheme = "https"
        mock_cos_config_obj.timeout = 60
        mock_cos_config_obj.max_retries = 3
        mock_cos_config_obj.url_expires = 3600
        mock_get_cos_config.return_value = mock_cos_config_obj
        
        # 准备测试数据
        mock_client = MagicMock()
        mock_client.put_object.return_value = {"ETag": "test-etag"}
        mock_cos_client_class.return_value = mock_client
        
        # 创建存储服务实例
        service = COSStorage()
        
        # 模拟文件上传
        file_content = b"test file content"
        file_key = "test/file.txt"
        mime_type = "text/plain"
        
        # 执行上传
        result = await service.upload(file_content, file_key, mime_type)
        
        # 验证结果
        assert result is not None
        assert result.key == file_key
        assert result.size == len(file_content)
        assert result.mime_type == mime_type
        assert mock_client.put_object.called
    
    @pytest.mark.asyncio
    @patch("app.services.image.storage.cos_storage.get_cos_config")
    @patch("qcloud_cos.CosS3Client")
    @patch("qcloud_cos.CosConfig")
    async def test_download(self, mock_cos_config, mock_cos_client_class, mock_get_cos_config):
        """测试文件下载功能"""
        # 设置mock配置
        mock_cos_config_obj = MagicMock()
        mock_cos_config_obj.secret_id = "test_secret_id"
        mock_cos_config_obj.secret_key = "test_secret_key"
        mock_cos_config_obj.bucket = "test-bucket"
        mock_cos_config_obj.region = "test-region"
        mock_cos_config_obj.scheme = "https"
        mock_cos_config_obj.timeout = 60
        mock_cos_config_obj.max_retries = 3
        mock_cos_config_obj.url_expires = 3600
        mock_get_cos_config.return_value = mock_cos_config_obj
        
        # 准备测试数据
        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_body = MagicMock()
        mock_body.read.return_value = b"test file content"
        mock_response.__getitem__.side_effect = lambda key: mock_body if key == 'Body' else "text/plain"
        mock_response.get.return_value = "text/plain"
        mock_client.get_object.return_value = mock_response
        mock_cos_client_class.return_value = mock_client
        
        # 创建存储服务实例
        service = COSStorage()
        
        # 下载文件
        file_key = "test/file.txt"
        result = await service.download(file_key)
        
        # 验证结果
        assert result is not None
        assert result.data == b"test file content"
        assert result.size == len(b"test file content")
        assert result.mime_type == "text/plain"
        assert mock_client.get_object.called
    
    @pytest.mark.asyncio
    @patch("app.services.image.storage.cos_storage.get_cos_config")
    @patch("qcloud_cos.CosS3Client")
    @patch("qcloud_cos.CosConfig")
    async def test_delete(self, mock_cos_config, mock_cos_client_class, mock_get_cos_config):
        """测试删除文件功能"""
        # 设置mock配置
        mock_cos_config_obj = MagicMock()
        mock_cos_config_obj.secret_id = "test_secret_id"
        mock_cos_config_obj.secret_key = "test_secret_key"
        mock_cos_config_obj.bucket = "test-bucket"
        mock_cos_config_obj.region = "test-region"
        mock_cos_config_obj.scheme = "https"
        mock_cos_config_obj.timeout = 60
        mock_cos_config_obj.max_retries = 3
        mock_cos_config_obj.url_expires = 3600
        mock_get_cos_config.return_value = mock_cos_config_obj
        
        # 准备测试数据
        mock_client = MagicMock()
        mock_cos_client_class.return_value = mock_client
        
        # 创建存储服务实例
        service = COSStorage()
        
        # 删除文件
        file_key = "test/file.txt"
        result = await service.delete(file_key)
        
        # 验证结果
        assert result is True
        assert mock_client.delete_object.called
    
    def test_prompt_hash_generation(self):
        """测试提示词哈希生成逻辑（纯逻辑测试）"""
        # 测试基本哈希生成
        prompt = "test prompt"
        model_name = "test_model"
        width = 1024
        height = 768
        
        # 生成哈希
        hash_input = f"{prompt}|{model_name}|{width}x{height}"
        expected_hash = hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
        
        # 验证哈希格式
        assert len(expected_hash) == 64  # SHA256哈希长度
        assert all(c in '0123456789abcdef' for c in expected_hash)  # 十六进制格式
        
        # 测试不同输入产生不同哈希
        different_prompt = "different prompt"
        different_hash = hashlib.sha256(
            f"{different_prompt}|{model_name}|{width}x{height}".encode('utf-8')
        ).hexdigest()
        assert expected_hash != different_hash
    
    def test_user_isolation_logic(self):
        """测试用户隔离逻辑（纯逻辑测试）"""
        # 测试用户隔离开启的情况
        user_id = "test_user_123"
        file_key = f"images/{user_id}/20240101/test.jpg"
        
        # 验证用户可以访问自己的文件
        assert self._can_access_image(file_key, user_id, True)
        
        # 验证其他用户不能访问
        other_user_id = "other_user_456"
        assert not self._can_access_image(file_key, other_user_id, True)
        
        # 测试用户隔离关闭的情况
        assert self._can_access_image(file_key, other_user_id, False)
        
        # 测试系统文件访问
        system_key = "system/test.jpg"
        assert not self._can_access_image(system_key, user_id, True)
        assert self._can_access_image(system_key, user_id, False)
    
    @staticmethod
    def _can_access_image(cos_key: str, user_id: str, user_isolation: bool = True) -> bool:
        """检查用户是否可以访问指定的图片"""
        if not user_isolation:
            return True
        
        # 从key中提取用户ID进行验证
        # 格式: images/{user_id}/{date}/{filename}
        key_parts = cos_key.split('/')
        if len(key_parts) >= 3 and key_parts[0] == 'images':
            image_user_id = key_parts[1]
            return image_user_id == user_id
        return False


if __name__ == "__main__":
    pytest.main([__file__])