"""
图片文件服务集成测试
测试图片文件的访问和下载功能
"""
import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.images
class TestImagesIntegration:
    """图片文件服务集成测试"""

    def test_get_image_file_requires_token(self, client: HTTPTestClient):
        """测试访问图片文件需要token参数"""
        response = client.get("/images/test_image.jpg")
        # 缺少access_token参数会返回422
        assert response.status_code == 422
        
    def test_get_image_file_unauthorized(self, client: HTTPTestClient):
        """测试使用无效token访问图片文件"""
        response = client.get("/images/test_image.jpg?access_token=invalid_token")
        assert response.status_code == 401

    def test_get_storage_stats_requires_token(self, client: HTTPTestClient):
        """测试访问存储统计需要token参数"""
        response = client.get("/images/stats")
        # 缺少access_token参数会返回422
        assert response.status_code == 422

    def test_get_storage_stats_unauthorized(self, client: HTTPTestClient):
        """测试使用无效token访问存储统计"""
        response = client.get("/images/stats?access_token=invalid_token")
        assert response.status_code == 401 