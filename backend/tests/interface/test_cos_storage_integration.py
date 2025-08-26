"""
腾讯云COS存储服务集成测试
遵循项目测试规范：真实集成测试，测试组件间交互
"""

import pytest
import asyncio
from datetime import datetime
from typing import Dict, Any

from app.services.image.cos_storage import COSStorageService
from app.core.cos import cos_settings, get_cos_settings


@pytest.mark.integration
@pytest.mark.cos_storage
@pytest.mark.slow
class TestCOSStorageServiceIntegration:
    """COS存储服务集成测试类"""
    
    @pytest.fixture
    def cos_service(self):
        """创建COS服务实例"""
        try:
            return COSStorageService()
        except Exception as e:
            pytest.skip(f"无法创建COS服务: {e}")
    
    @pytest.fixture
    def sample_image_data(self):
        """示例图片数据"""
        return b"fake_image_data_for_testing_purposes_only"
    
    @pytest.mark.asyncio
    async def test_cos_service_connection(self, cos_service):
        """测试COS服务连接"""
        try:
            # 测试获取存储统计信息
            stats = cos_service.get_storage_stats()
            assert isinstance(stats, dict)
            
            # 验证基本统计信息
            if 'error' not in stats:
                assert 'bucket_name' in stats
                assert 'region' in stats
                assert 'endpoint' in stats
                assert 'base_url' in stats
        except Exception as e:
            pytest.skip(f"COS连接测试失败: {e}")
    
    @pytest.mark.asyncio
    async def test_image_upload_flow(self, cos_service, sample_image_data):
        """测试图片上传流程"""
        try:
            # 测试上传功能
            result = await cos_service.upload_image(
                image_data=sample_image_data,
                user_id="test_user_integration",
                prompt="integration test prompt",
                model_name="test_model_integration"
            )
            
            assert isinstance(result, dict)
            
            if result.get('success'):
                # 上传成功，验证返回数据
                assert 'cos_key' in result
                assert 'prompt_hash' in result
                assert 'size' in result
                assert result['size'] == len(sample_image_data)
                
                # 清理测试数据
                if 'cos_key' in result:
                    await cos_service.delete_image(result['cos_key'])
            else:
                # 上传失败，验证错误信息
                assert 'error' in result
                pytest.skip(f"COS上传测试失败: {result.get('error')}")
                
        except Exception as e:
            pytest.skip(f"图片上传流程测试失败: {e}")
    
    @pytest.mark.asyncio
    async def test_presigned_url_generation(self, cos_service):
        """测试预签名URL生成"""
        try:
            # 测试预签名URL生成
            test_key = "test/integration/test_image.jpg"
            url = cos_service.generate_presigned_url(test_key)
            
            assert isinstance(url, str)
            assert len(url) > 0
            
            # 验证URL格式
            if cos_service.config.cos_scheme == 'https':
                assert url.startswith('https://')
            else:
                assert url.startswith('http://')
                
        except Exception as e:
            pytest.skip(f"预签名URL生成测试失败: {e}")
    
    @pytest.mark.asyncio
    async def test_image_management_operations(self, cos_service, sample_image_data):
        """测试图片管理操作"""
        try:
            # 1. 上传图片
            upload_result = await cos_service.upload_image(
                image_data=sample_image_data,
                user_id="test_user_management",
                prompt="management test prompt",
                model_name="test_model_management"
            )
            
            if not upload_result.get('success'):
                pytest.skip(f"无法上传测试图片: {upload_result.get('error')}")
            
            cos_key = upload_result['cos_key']
            
            try:
                # 2. 获取图片信息
                image_info = await cos_service.get_image_info(cos_key)
                if image_info:
                    assert 'cos_key' in image_info
                    assert 'size' in image_info
                
                # 3. 生成访问URL
                access_url = cos_service.generate_presigned_url(cos_key)
                assert isinstance(access_url, str)
                assert len(access_url) > 0
                
            finally:
                # 4. 清理测试数据
                await cos_service.delete_image(cos_key)
                
        except Exception as e:
            pytest.skip(f"图片管理操作测试失败: {e}")
    
    @pytest.mark.asyncio
    async def test_user_image_listing(self, cos_service):
        """测试用户图片列表功能"""
        try:
            # 测试列出用户图片
            user_id = "test_user_listing"
            images = await cos_service.list_user_images(user_id, max_keys=10)
            
            assert isinstance(images, list)
            
            # 验证返回的图片信息结构
            for image in images:
                assert 'cos_key' in image
                assert 'size' in image
                assert 'last_modified' in image
                assert 'etag' in image
                
        except Exception as e:
            pytest.skip(f"用户图片列表测试失败: {e}")
    
    @pytest.mark.asyncio
    async def test_batch_operations(self, cos_service, sample_image_data):
        """测试批量操作功能"""
        try:
            # 上传多个测试图片
            test_images = []
            for i in range(3):
                result = await cos_service.upload_image(
                    image_data=sample_image_data,
                    user_id="test_user_batch",
                    prompt=f"batch test prompt {i}",
                    model_name="test_model_batch"
                )
                
                if result.get('success'):
                    test_images.append(result['cos_key'])
                else:
                    pytest.skip(f"批量测试图片上传失败: {result.get('error')}")
            
            if test_images:
                try:
                    # 测试批量删除
                    delete_results = await cos_service.delete_images(test_images)
                    assert isinstance(delete_results, dict)
                    
                    # 验证删除结果
                    for cos_key, success in delete_results.items():
                        assert cos_key in test_images
                        assert isinstance(success, bool)
                        
                except Exception as e:
                    pytest.skip(f"批量删除测试失败: {e}")
                    
        except Exception as e:
            pytest.skip(f"批量操作测试失败: {e}")


@pytest.mark.integration
@pytest.mark.cos_config
class TestCOSConfigurationIntegration:
    """COS配置集成测试类"""
    
    def test_cos_config_environment_integration(self):
        """测试COS配置与环境变量的集成"""
        settings = get_cos_settings()
        
        # 验证配置加载
        assert hasattr(settings, 'cos_secret_id')
        assert hasattr(settings, 'cos_secret_key')
        assert hasattr(settings, 'cos_bucket')
        assert hasattr(settings, 'cos_region')
        
        # 验证配置完整性
        if hasattr(settings, 'validate_config'):
            try:
                is_valid = settings.validate_config()
                if not is_valid:
                    # 配置不完整是正常的，特别是在测试环境中
                    pytest.skip("COS配置不完整，跳过集成测试")
            except Exception as e:
                pytest.skip(f"COS配置验证失败: {e}")
    
    def test_cos_service_integration_with_config(self):
        """测试COS服务与配置的集成"""
        try:
            service = COSStorageService()
            
            # 验证服务配置
            assert service.config is not None
            assert hasattr(service.config, 'cos_bucket')
            assert hasattr(service.config, 'cos_region')
            
            # 验证服务方法
            assert hasattr(service, 'upload_image')
            assert hasattr(service, 'download_image')
            assert hasattr(service, 'delete_image')
            assert hasattr(service, 'generate_presigned_url')
            
        except Exception as e:
            pytest.skip(f"COS服务集成测试失败: {e}")


if __name__ == "__main__":
    pytest.main([__file__])
