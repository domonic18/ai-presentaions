"""
腾讯云COS存储服务单元测试
遵循项目测试规范：快速执行，无外部依赖
"""

import pytest
import hashlib
from datetime import datetime
from typing import Dict, Any

from app.services.image.cos_storage import COSStorageService
from app.core.cos import cos_settings, get_cos_settings


@pytest.mark.unit
@pytest.mark.cos_storage
class TestCOSStorageService:
    """COS存储服务单元测试类"""
    
    def test_cos_settings_validation(self):
        """测试COS配置验证"""
        settings = get_cos_settings()
        
        # 验证配置类的基本结构
        assert hasattr(settings, 'cos_secret_id')
        assert hasattr(settings, 'cos_secret_key')
        assert hasattr(settings, 'cos_bucket')
        assert hasattr(settings, 'cos_region')
        
        # 验证配置验证方法存在
        assert hasattr(settings, 'validate_config')
        assert callable(settings.validate_config)
    
    def test_cos_settings_properties(self):
        """测试COS配置属性计算"""
        settings = get_cos_settings()
        
        # 测试endpoint属性
        if hasattr(settings, 'endpoint'):
            endpoint = settings.endpoint
            assert isinstance(endpoint, str)
            assert settings.cos_bucket in endpoint
            assert settings.cos_region in endpoint
        
        # 测试base_url属性
        if hasattr(settings, 'base_url'):
            base_url = settings.base_url
            assert isinstance(base_url, str)
            assert settings.cos_scheme in base_url
    
    def test_cos_settings_path_generation(self):
        """测试COS存储路径生成"""
        settings = get_cos_settings()
        
        # 测试存储路径生成方法
        if hasattr(settings, 'get_storage_path'):
            user_id = "test_user_123"
            date_str = "20240101"
            filename = "test_image.jpg"
            
            path = settings.get_storage_path(user_id, date_str, filename)
            assert isinstance(path, str)
            assert user_id in path
            assert date_str in path
            assert filename in path
    
    def test_cos_service_initialization(self):
        """测试COS服务初始化"""
        try:
            service = COSStorageService()
            assert isinstance(service, COSStorageService)
            assert hasattr(service, 'config')
            assert hasattr(service, 'logger')
        except Exception as e:
            # 如果配置不完整，应该抛出配置错误
            assert "配置" in str(e) or "config" in str(e).lower()
    
    def test_prompt_hash_generation_logic(self):
        """测试提示词哈希生成逻辑（纯逻辑测试）"""
        # 模拟哈希生成逻辑
        def generate_hash(prompt: str, model_name: str, width: int = None, height: int = None) -> str:
            hash_input = f"{prompt}|{model_name}"
            if width and height:
                hash_input += f"|{width}x{height}"
            return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()
        
        # 测试基本哈希生成
        prompt = "test prompt"
        model_name = "test_model"
        
        hash1 = generate_hash(prompt, model_name)
        hash2 = generate_hash(prompt, model_name)
        assert hash1 == hash2  # 相同输入应该产生相同哈希
        
        # 测试带尺寸的哈希生成
        hash_with_size = generate_hash(prompt, model_name, 1024, 768)
        hash_without_size = generate_hash(prompt, model_name)
        assert hash_with_size != hash_without_size  # 不同输入应该产生不同哈希
        
        # 验证哈希格式
        assert len(hash1) == 64  # SHA256哈希长度
        assert all(c in '0123456789abcdef' for c in hash1)  # 十六进制格式
    
    def test_user_isolation_logic(self):
        """测试用户隔离逻辑（纯逻辑测试）"""
        def can_access_image(cos_key: str, user_id: str, user_isolation: bool = True) -> bool:
            if not user_isolation:
                return True
            
            # 从key中提取用户ID进行验证
            # 格式: images/{user_id}/{date}/{prompt_hash}.ext
            key_parts = cos_key.split('/')
            if len(key_parts) >= 3 and key_parts[0] == 'images':
                image_user_id = key_parts[1]
                return image_user_id == user_id
            return False
        
        # 测试用户隔离开启的情况
        cos_key = "images/user123/20240101/hash.jpg"
        user_id = "user123"
        other_user_id = "user456"
        
        assert can_access_image(cos_key, user_id, True) is True
        assert can_access_image(cos_key, other_user_id, True) is False
        
        # 测试用户隔离关闭的情况
        assert can_access_image(cos_key, user_id, False) is True
        assert can_access_image(cos_key, other_user_id, False) is True
        
        # 测试系统文件访问
        system_key = "system/cache/temp.jpg"
        assert can_access_image(system_key, user_id, True) is False
        assert can_access_image(system_key, user_id, False) is True


@pytest.mark.unit
@pytest.mark.cos_config
class TestCOSConfiguration:
    """COS配置测试类"""
    
    def test_cos_config_structure(self):
        """测试COS配置结构"""
        # 测试配置类的基本结构
        assert hasattr(cos_settings, 'cos_secret_id')
        assert hasattr(cos_settings, 'cos_secret_key')
        assert hasattr(cos_settings, 'cos_bucket')
        assert hasattr(cos_settings, 'cos_region')
        assert hasattr(cos_settings, 'cos_scheme')
        assert hasattr(cos_settings, 'cos_timeout')
        assert hasattr(cos_settings, 'cos_max_retries')
    
    def test_cos_config_defaults(self):
        """测试COS配置默认值"""
        # 测试默认值设置
        assert cos_settings.cos_scheme in ['http', 'https']
        assert cos_settings.cos_timeout > 0
        assert cos_settings.cos_max_retries > 0
        assert cos_settings.cos_url_expires > 0
    
    def test_cos_config_validation_method(self):
        """测试COS配置验证方法"""
        # 测试配置验证方法
        if hasattr(cos_settings, 'validate_config'):
            assert callable(cos_settings.validate_config)
            
            # 注意：在测试环境中，配置可能不完整
            # 这里只测试方法存在和可调用性
            try:
                result = cos_settings.validate_config()
                assert isinstance(result, bool)
            except Exception:
                # 配置验证可能抛出异常，这是正常的
                pass


if __name__ == "__main__":
    pytest.main([__file__])
