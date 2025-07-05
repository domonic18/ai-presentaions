"""
生成图片管理API集成测试
"""

import uuid
import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.images
class TestImagesIntegration:
    """生成图片管理集成测试类"""

    def test_create_image_record_success(self, client: HTTPTestClient, authenticated_user):
        """测试创建图片记录成功"""
        # 1. 准备图片数据
        image_data = {
            "prompt": "A beautiful sunset over mountains",
            "image_url": "https://example.com/generated_image.png",
            "model_name": "dall-e-3",
            "width": 1024,
            "height": 1024
        }
        
        # 2. 创建图片记录
        response = client.post("/images/", json=image_data)
        assert response.status_code == 201
        
        # 3. 验证响应
        created_image = response.json()
        assert created_image["prompt"] == image_data["prompt"]
        assert created_image["image_url"] == image_data["image_url"]
        assert created_image["model_name"] == image_data["model_name"]
        assert "id" in created_image
        assert "created_at" in created_image

    def test_get_images_list(self, client: HTTPTestClient, authenticated_user):
        """测试获取图片列表"""
        # 1. 先创建几个图片记录
        for i in range(3):
            image_data = {
                "prompt": f"Test image prompt {i}",
                "image_url": f"https://example.com/image_{i}.png",
                "model_name": "dall-e-3",
                "width": 512,
                "height": 512
            }
            client.post("/images/", json=image_data)
        
        # 2. 获取图片列表
        response = client.get("/images/")
        assert response.status_code == 200
        
        # 3. 验证响应
        result = response.json()
        assert "images" in result
        assert "total" in result
        assert result["total"] >= 3
        assert len(result["images"]) >= 3

    def test_get_image_by_id(self, client: HTTPTestClient, authenticated_user):
        """测试获取单个图片详情"""
        # 1. 创建图片记录
        image_data = {
            "prompt": "Detailed image test",
            "image_url": "https://example.com/detailed_image.png",
            "model_name": "dall-e-3",
            "width": 1024,
            "height": 1024
        }
        
        create_response = client.post("/images/", json=image_data)
        assert create_response.status_code == 201
        image_id = create_response.json()["id"]
        
        # 2. 获取图片详情
        response = client.get(f"/images/{image_id}")
        assert response.status_code == 200
        
        # 3. 验证响应
        image = response.json()
        assert image["id"] == image_id
        assert image["prompt"] == image_data["prompt"]

    def test_delete_image(self, client: HTTPTestClient, authenticated_user):
        """测试删除图片"""
        # 1. 创建图片记录
        image_data = {
            "prompt": "Image to be deleted",
            "image_url": "https://example.com/to_delete.png",
            "model_name": "dall-e-3",
            "width": 512,
            "height": 512
        }
        
        create_response = client.post("/images/", json=image_data)
        assert create_response.status_code == 201
        image_id = create_response.json()["id"]
        
        # 2. 删除图片
        response = client.delete(f"/images/{image_id}")
        assert response.status_code == 204
        
        # 3. 验证图片已删除
        get_response = client.get(f"/images/{image_id}")
        assert get_response.status_code == 404

    def test_generate_image(self, client: HTTPTestClient, authenticated_user):
        """测试生成图片功能"""
        # 1. 准备生成请求
        generation_request = {
            "prompt": "A futuristic city at night",
            "model_name": "dall-e-3",
            "width": 1024,
            "height": 1024
        }
        
        # 2. 发送生成请求
        response = client.post("/images/generate", json=generation_request)
        assert response.status_code == 200
        
        # 3. 验证响应格式
        result = response.json()
        assert result["success"] is True
        assert "image" in result
        assert "url" in result["image"]
        assert "id" in result["image"]
        assert result["image"]["prompt"] == generation_request["prompt"]

    def test_get_images_by_model(self, client: HTTPTestClient, authenticated_user):
        """测试根据模型获取图片列表"""
        # 1. 创建使用特定模型的图片
        model_name = "dall-e-3"
        for i in range(2):
            image_data = {
                "prompt": f"Model test image {i}",
                "image_url": f"https://example.com/model_image_{i}.png",
                "model_name": model_name,
                "width": 512,
                "height": 512
            }
            client.post("/images/", json=image_data)
        
        # 2. 根据模型获取图片列表
        response = client.get(f"/images/models/{model_name}/images")
        assert response.status_code == 200
        
        # 3. 验证响应
        result = response.json()
        assert "images" in result
        assert "total" in result
        assert result["total"] >= 2

    def test_get_image_count(self, client: HTTPTestClient, authenticated_user):
        """测试获取图片统计"""
        # 1. 创建几个图片记录
        for i in range(3):
            image_data = {
                "prompt": f"Count test image {i}",
                "image_url": f"https://example.com/count_image_{i}.png",
                "model_name": "dall-e-3",
                "width": 512,
                "height": 512
            }
            client.post("/images/", json=image_data)
        
        # 2. 获取图片统计
        response = client.get("/images/stats/count")
        assert response.status_code == 200
        
        # 3. 验证响应
        stats = response.json()
        assert "total_images" in stats
        assert stats["total_images"] >= 3

    def test_image_access_control(self, client: HTTPTestClient, authenticated_user, multiple_users):
        """测试图片访问权限控制"""
        # 1. 用户A创建图片
        image_data = {
            "prompt": "Private image test",
            "image_url": "https://example.com/private_image.png",
            "model_name": "dall-e-3",
            "width": 512,
            "height": 512
        }
        
        create_response = client.post("/images/", json=image_data)
        assert create_response.status_code == 201
        image_id = create_response.json()["id"]
        
        # 2. 创建并登录用户B
        user_b = multiple_users[1]
        login_data = {
            "username": user_b["email"],
            "password": user_b["password"]
        }
        
        login_response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response.status_code == 200
        
        user_b_token = login_response.json()["access_token"]
        client.set_auth_token(user_b_token)
        
        # 3. 用户B尝试访问用户A的图片，应该失败
        response = client.get(f"/images/{image_id}")
        assert response.status_code == 403  # 或404，取决于具体实现

    def test_image_pagination(self, client: HTTPTestClient, authenticated_user):
        """测试图片列表分页"""
        # 1. 创建多个图片记录
        for i in range(15):
            image_data = {
                "prompt": f"Pagination test image {i}",
                "image_url": f"https://example.com/page_image_{i}.png",
                "model_name": "dall-e-3",
                "width": 512,
                "height": 512
            }
            client.post("/images/", json=image_data)
        
        # 2. 测试第一页
        response = client.get("/images/?skip=0&limit=10")
        assert response.status_code == 200
        
        first_page = response.json()
        assert len(first_page["images"]) == 10
        assert first_page["total"] >= 15
        
        # 3. 测试第二页
        response = client.get("/images/?skip=10&limit=10")
        assert response.status_code == 200
        
        second_page = response.json()
        assert len(second_page["images"]) >= 5  # 至少有5个

    def test_image_validation_errors(self, client: HTTPTestClient, authenticated_user):
        """测试图片数据验证错误"""
        # 1. 测试缺少必填字段
        invalid_data = {
            "image_url": "https://example.com/invalid.png"
            # 缺少 prompt
        }
        
        response = client.post("/images/", json=invalid_data)
        assert response.status_code == 422
        
        # 2. 测试无效的数据类型
        invalid_data = {
            "prompt": "Test prompt",
            "image_url": "https://example.com/test.png",
            "model_name": "dall-e-3",
            "width": "invalid_width"  # 应该是整数
        }
        
        response = client.post("/images/", json=invalid_data)
        # 数据类型错误会返回422
        assert response.status_code == 422

    def test_unauthorized_access(self, client: HTTPTestClient):
        """测试未认证访问"""
        # 1. 尝试获取图片列表
        response = client.get("/images/")
        assert response.status_code == 403  # FastAPI returns 403 for missing auth
        
        # 2. 尝试创建图片记录
        image_data = {
            "prompt": "Unauthorized test",
            "image_url": "https://example.com/unauthorized.png",
            "model_name": "dall-e-3"
        }
        
        response = client.post("/images/", json=image_data)
        assert response.status_code == 403  # FastAPI returns 403 for missing auth 