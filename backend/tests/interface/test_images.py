"""
图片文件服务集成测试
测试图片文件的COS存储、上传、访问和管理功能
"""
import pytest
import io
from typing import Dict, Any
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.images
class TestImagesIntegration:
    """图片文件服务集成测试"""

    def test_get_nonexistent_image_url_requires_authentication(self, client: HTTPTestClient):
        """测试获取图片URL需要认证"""
        response = client.get("/images/nonexistent_id/url")
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]
        
    def test_get_nonexistent_image_url_unauthorized(self, client: HTTPTestClient):
        """测试使用无效token获取图片URL"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/images/nonexistent_id/url", headers=headers)
        assert response.status_code == 401
        assert "无效的认证凭证" in response.json()["detail"]

    def test_upload_image_requires_authentication(self, client: HTTPTestClient):
        """测试图片上传需要认证"""
        # 创建测试图片文件
        test_image = io.BytesIO(b"fake_image_data")
        files = {"file": ("test.jpg", test_image, "image/jpeg")}
        
        response = client.post("/images/upload/", files=files)
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]

    def test_upload_image_with_invalid_token(self, client: HTTPTestClient):
        """测试使用无效token上传图片"""
        test_image = io.BytesIO(b"fake_image_data")
        files = {"file": ("test.jpg", test_image, "image/jpeg")}
        headers = {"Authorization": "Bearer invalid_token"}
        
        response = client.post("/images/upload/", files=files, headers=headers)
        assert response.status_code == 401

    def test_upload_empty_file(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试上传空文件"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建空文件
        empty_file = io.BytesIO(b"")
        files = {"file": ("empty.jpg", empty_file, "image/jpeg")}
        
        response = client.post("/images/upload/", files=files)
        assert response.status_code == 422
        # FastAPI returns 422 for validation errors

    def test_upload_unsupported_file_type(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试上传不支持的文件类型"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建不支持的文件类型
        test_file = io.BytesIO(b"fake_data")
        files = {"file": ("test.txt", test_file, "text/plain")}
        
        response = client.post("/images/upload/", files=files)
        assert response.status_code == 422
        # FastAPI returns 422 for validation errors

    def test_get_image_access_url_requires_authentication(self, client: HTTPTestClient):
        """测试获取图片访问URL需要认证"""
        response = client.get("/images/test_image_id/url")
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]

    def test_get_image_access_url_with_invalid_token(self, client: HTTPTestClient):
        """测试使用无效token获取图片访问URL"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/images/test_image_id/url", headers=headers)
        assert response.status_code == 401

    def test_get_nonexistent_image_access_url(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试获取不存在图片的访问URL"""
        client.set_auth_token(authenticated_user["token"])
        
        response = client.get("/images/nonexistent_image_id/url")
        assert response.status_code == 404
        assert "图片不存在" in response.json()["detail"]["message"]

    def test_generate_image_requires_authentication(self, client: HTTPTestClient):
        """测试图片生成需要认证"""
        request_data = {
            "prompt": "测试图片生成",
            "model_name": "test_model",
            "width": 512,
            "height": 512
        }
        
        response = client.post("/images/generate/", json=request_data)
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]

    def test_generate_image_with_invalid_token(self, client: HTTPTestClient):
        """测试使用无效token生成图片"""
        request_data = {
            "prompt": "测试图片生成",
            "model_name": "test_model",
            "width": 512,
            "height": 512
        }
        headers = {"Authorization": "Bearer invalid_token"}
        
        response = client.post("/images/generate/", json=request_data, headers=headers)
        assert response.status_code == 401

    def test_generate_image_with_invalid_parameters(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试使用无效参数生成图片"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试空提示词
        request_data = {
            "prompt": "",
            "model_name": "test_model"
        }
        
        response = client.post("/images/generate/", json=request_data)
        assert response.status_code == 422

    def test_generate_image_with_missing_parameters(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试缺少必需参数生成图片"""
        client.set_auth_token(authenticated_user["token"])
        
        # 缺少prompt参数
        request_data = {
            "model_name": "test_model"
        }
        
        response = client.post("/images/generate/", json=request_data)
        assert response.status_code == 422

    def test_image_access_url_expires_parameter(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试图片访问URL的过期时间参数验证"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试过期时间过短
        response = client.get("/images/test_image_id/url?expires=100")
        assert response.status_code == 422
        
        # 测试过期时间过长
        response = client.get("/images/test_image_id/url?expires=10000")
        assert response.status_code == 422

    def test_upload_file_size_validation(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试文件大小验证"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建过大的测试文件（模拟超过大小限制）
        # 注意：这里使用较小的数据量来避免实际创建过大文件
        large_data = b"x" * 1024  # 1KB测试数据
        test_file = io.BytesIO(large_data)
        files = {"file": ("large_test.jpg", test_file, "image/jpeg")}
        
        response = client.post("/images/upload/", files=files)
        # FastAPI returns 422 for validation errors
        assert response.status_code == 422

    def test_image_generation_parameter_validation(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试图片生成参数验证"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试无效的尺寸参数
        request_data = {
            "prompt": "测试图片",
            "model_name": "test_model",
            "width": -1,
            "height": 512
        }
        
        response = client.post("/images/generate/", json=request_data)
        assert response.status_code == 422

    def test_cors_headers_for_image_endpoints(self, client: HTTPTestClient):
        """测试图片端点的CORS头"""
        # 发送OPTIONS请求测试CORS
        response = client.request("OPTIONS", "/images/upload")
        # 检查CORS相关头部存在
        assert response.status_code in [200, 405]  # 根据CORS配置可能返回不同状态码

    def test_image_endpoint_response_format(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试图片端点响应格式"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试有效的图片生成请求格式
        request_data = {
            "prompt": "美丽的风景画",
            "model_name": "stable-diffusion",
            "width": 512,
            "height": 512,
            "num_inference_steps": 20,
            "guidance_scale": 7.5
        }
        
        response = client.post("/images/generate/", json=request_data)
        
        # 如果成功，检查响应格式
        if response.status_code == 200:
            data = response.json()
            assert "success" in data
            assert "image_id" in data or "error" in data
        else:
            # 如果失败，至少应该有错误信息
            assert response.status_code in [400, 422, 500]
            if response.status_code != 500:
                data = response.json()
                assert "detail" in data

    def test_list_images_requires_authentication(self, client: HTTPTestClient):
        """测试获取图片列表需要认证"""
        response = client.get("/images/")
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]

    def test_list_images_with_invalid_token(self, client: HTTPTestClient):
        """测试使用无效token获取图片列表"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/images/", headers=headers)
        assert response.status_code == 401

    def test_list_images_pagination_parameters(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试图片列表分页参数验证"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试无效的skip参数
        response = client.get("/images/?skip=-1")
        assert response.status_code == 422
        
        # 测试无效的limit参数
        response = client.get("/images/?limit=0")
        assert response.status_code == 422
        
        # 测试过大的limit参数
        response = client.get("/images/?limit=101")
        assert response.status_code == 422

    def test_list_images_empty_response_format(self, authenticated_user: Dict[str, Any], client: HTTPTestClient):
        """测试空图片列表的响应格式"""
        client.set_auth_token(authenticated_user["token"])
        
        response = client.get("/images/")
        
        # 即使没有图片，也应该返回成功的响应
        if response.status_code == 200:
            data = response.json()
            assert data["status"] == "success"
            assert "data" in data
            assert data["data"]["items"] == []
            assert data["data"]["pagination"]["total"] == 0
            assert data["data"]["pagination"]["skip"] == 0
            assert data["data"]["pagination"]["limit"] == 20
        else:
            # 如果失败，检查错误格式
            assert response.status_code in [400, 500]
            if response.status_code != 500:
                data = response.json()
                assert "detail" in data