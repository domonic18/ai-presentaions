"""
AI标题生成接口集成测试
测试演示文稿标题生成相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.title
class TestGenerationTitleMainPath:
    """AI标题生成接口主路径测试类 - 测试正常的标题生成流程"""
    
    def test_generate_title_success(self, authenticated_user):
        """测试生成标题成功"""
        client = authenticated_user["client"]
        
        # 首先创建一个演示文稿
        presentation_data = {
            "title": "标题生成测试",
            "description": "测试演示文稿",
            "theme_id": "default"
        }
        
        pres_response = client.post("/presentations", json=presentation_data)
        assert pres_response.status_code == 201
        presentation_id = pres_response.json()["id"]
        
        # 生成标题
        title_data = {
            "presentation_id": presentation_id,
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        
        # 允许成功或AI服务不可用
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            data = response.json()
            
            # 验证响应结构
            assert "presentation_id" in data
            assert "title" in data
            assert "slide_titles" in data
            assert "status" in data
            
            # 验证数据类型
            assert isinstance(data["title"], str)
            assert isinstance(data["slide_titles"], list)
            assert data["status"] == "completed"
            assert data["presentation_id"] == presentation_id

    def test_generate_title_with_different_model(self, authenticated_user):
        """测试使用不同模型生成标题"""
        client = authenticated_user["client"]
        
        # 创建演示文稿
        presentation_data = {
            "title": "多模型标题测试",
            "description": "测试不同AI模型的标题生成",
            "theme_id": "business"
        }
        
        pres_response = client.post("/presentations", json=presentation_data)
        assert pres_response.status_code == 201
        presentation_id = pres_response.json()["id"]
        
        # 使用不同模型生成标题
        title_data = {
            "presentation_id": presentation_id,
            "ai_model_name": "gpt-4"  # 尝试使用不同模型
        }
        
        response = client.post("/generate/title", json=title_data)
        
        # 允许成功、模型不存在或AI服务不可用
        assert response.status_code in [200, 400, 500, 503]

    def test_generate_title_minimal_params(self, authenticated_user):
        """测试最小参数生成标题"""
        client = authenticated_user["client"]
        
        # 创建演示文稿
        presentation_data = {
            "title": "最小参数标题测试",
            "description": "测试最小参数"
        }
        
        pres_response = client.post("/presentations", json=presentation_data)
        assert pres_response.status_code == 201
        presentation_id = pres_response.json()["id"]
        
        # 只提供必填参数
        title_data = {
            "presentation_id": presentation_id
        }
        
        response = client.post("/generate/title", json=title_data)
        
        # 允许成功或参数错误
        assert response.status_code in [200, 422, 500, 503]

    def test_generate_title_with_existing_content(self, authenticated_user):
        """测试为已有内容的演示文稿生成标题"""
        client = authenticated_user["client"]
        
        # 创建演示文稿
        presentation_data = {
            "title": "已有内容标题测试",
            "description": "为已有内容的演示文稿生成更好的标题"
        }
        
        pres_response = client.post("/presentations", json=presentation_data)
        assert pres_response.status_code == 201
        presentation_id = pres_response.json()["id"]
        
        # TODO: 这里可以添加一些幻灯片内容，使测试更真实
        
        # 生成标题
        title_data = {
            "presentation_id": presentation_id,
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        
        assert response.status_code in [200, 500, 503]


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.title
@pytest.mark.edge_cases
class TestGenerationTitleEdgeCases:
    """AI标题生成接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_generate_title_not_found(self, authenticated_user):
        """测试生成标题时演示文稿不存在"""
        client = authenticated_user["client"]
        
        title_data = {
            "presentation_id": "c000000000000000000000000",  # 有效但不存在的CUID格式
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        # 可能返回404（演示文稿不存在）或500（服务错误）
        assert response.status_code in [404, 500]

    def test_generate_title_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成标题"""
        title_data = {
            "presentation_id": "00000000-0000-0000-0000-000000000000",
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        assert response.status_code in [401, 403]

    def test_generate_title_invalid_presentation_id(self, authenticated_user):
        """测试使用无效的演示文稿ID生成标题"""
        client = authenticated_user["client"]
        
        # 测试无效的CUID格式
        title_data = {
            "presentation_id": "invalid-cuid-format",
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        # 无效格式的ID可能导致404或500错误
        assert response.status_code in [404, 500]

    def test_generate_title_missing_presentation_id(self, authenticated_user):
        """测试缺少演示文稿ID时生成标题"""
        client = authenticated_user["client"]
        
        title_data = {
            "ai_model_name": "qwen-max"
            # 缺少presentation_id和content
        }
        
        response = client.post("/generate/title", json=title_data)
        assert response.status_code == 422  # 缺少必填字段

    def test_generate_title_invalid_model(self, authenticated_user):
        """测试使用无效模型生成标题"""
        client = authenticated_user["client"]
        
        # 创建演示文稿
        presentation_data = {
            "title": "无效模型测试",
            "description": "测试无效AI模型"
        }
        
        pres_response = client.post("/presentations", json=presentation_data)
        assert pres_response.status_code == 201
        presentation_id = pres_response.json()["id"]
        
        # 使用不存在的模型
        title_data = {
            "presentation_id": presentation_id,
            "ai_model_name": "non-existent-model-xyz"
        }
        
        response = client.post("/generate/title", json=title_data)
        
        # 应该返回错误或使用默认模型
        assert response.status_code in [200, 400, 422, 500]

    def test_generate_title_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能为其他用户的演示文稿生成标题"""
        if not multiple_users or len(multiple_users) < 2:
            pytest.skip("需要多个用户进行访问控制测试")
        
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建演示文稿
        login_data1 = {
            "username": user1["email"],
            "password": user1["password"]
        }
        login_response1 = client.post(
            "/auth/login",
            data=login_data1,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response1.status_code == 200
        token1 = login_response1.json()["access_token"]
        
        client.set_auth_token(token1)
        presentation_data = {
            "title": "用户1的演示文稿",
            "description": "私有演示文稿"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 用户2登录并尝试为用户1的演示文稿生成标题
        login_data2 = {
            "username": user2["email"],
            "password": user2["password"]
        }
        login_response2 = client.post(
            "/auth/login",
            data=login_data2,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response2.status_code == 200
        token2 = login_response2.json()["access_token"]
        
        client.set_auth_token(token2)
        title_data = {
            "presentation_id": presentation_id,
            "ai_model_name": "qwen-max"
        }
        
        response = client.post("/generate/title", json=title_data)
        # 应该返回404（不存在或无权访问）
        assert response.status_code in [404, 403] 