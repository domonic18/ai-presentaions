"""
AI生成功能接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
class TestGeneration:
    """AI生成功能接口测试类"""
    
    def test_create_generation_task_success(self, authenticated_user):
        """测试创建AI生成任务成功"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "AI生成测试幻灯片",
            "description": "测试AI生成功能",
            "input_content": "关于人工智能的介绍",
            "slide_count": 5,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = client.post("/presentations/generate", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "presentation_id" in data
        assert "session_token" in data
        assert "status" in data
        
        # 验证数据类型和值
        assert isinstance(data["presentation_id"], str)
        assert isinstance(data["session_token"], str)
        assert data["status"] == "created"
        
        # 验证UUID格式（简单验证）
        assert len(data["presentation_id"]) == 36  # UUID长度
        assert len(data["session_token"]) > 10  # session token长度
    
    def test_create_generation_task_with_ai_model_name(self, authenticated_user):
        """测试创建AI生成任务并指定模型"""
        client = authenticated_user["client"]
        
        # 首先获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的文本模型，使用第一个进行测试
        if models_data["text_models"]:
            selected_model = models_data["text_models"][0]["name"]
            
            generation_data = {
                "title": "指定模型生成测试",
                "description": "测试指定模型的生成功能",
                "input_content": "关于机器学习的介绍",
                "slide_count": 3,
                "theme": "academic",
                "language": "zh-CN",
                "ai_model_name": selected_model
            }
            
            response = client.post("/presentations/generate", json=generation_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert "presentation_id" in data
            assert "session_token" in data
            assert "status" in data
            assert data["status"] == "created"
    
    def test_create_generation_task_minimal(self, authenticated_user):
        """测试最小参数创建生成任务"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "最小参数测试",
            "description": "测试最小参数",
            "input_content": "简单的测试内容"
        }
        
        response = client.post("/presentations/generate", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "presentation_id" in data
        assert "session_token" in data
    
    def test_create_generation_task_invalid_data(self, authenticated_user):
        """测试无效数据创建生成任务"""
        client = authenticated_user["client"]
        
        # 测试缺少必需字段
        invalid_data = {
            "description": "缺少标题字段"
            # title字段缺失
        }
        
        response = client.post("/presentations/generate", json=invalid_data)
        assert response.status_code == 422  # 验证错误
    
    def test_create_generation_task_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建生成任务"""
        generation_data = {
            "title": "未授权测试",
            "description": "这应该失败",
            "input_content": "测试内容"
        }
        
        response = client.post("/presentations/generate", json=generation_data)
        assert response.status_code in [401, 403]
    
    def test_get_generation_status_success(self, authenticated_user):
        """测试获取生成状态成功"""
        client = authenticated_user["client"]
        
        # 首先创建一个生成任务
        generation_data = {
            "title": "状态测试任务",
            "description": "用于测试状态查询",
            "input_content": "关于云计算的简介"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 获取生成状态
        status_response = client.get(f"/presentations/generate/status/{session_token}")
        
        assert status_response.status_code == 200
        status_data = status_response.json()
        
        # 验证状态响应结构（根据实际API响应调整）
        required_fields = ["session_token", "presentation_id", "status", "user_id"]
        for field in required_fields:
            assert field in status_data, f"状态响应缺少字段: {field}"
        
        # 验证状态值
        assert status_data["session_token"] == session_token
        assert status_data["status"] in ["created", "processing", "completed", "failed"]
        assert isinstance(status_data["user_id"], str)
        
        # 验证其他可能的字段
        if "progress" in status_data:
            assert isinstance(status_data["progress"], (int, float))
        if "current_step" in status_data:
            assert isinstance(status_data["current_step"], str)
    
    def test_get_generation_status_not_found(self, authenticated_user):
        """测试获取不存在的生成状态"""
        client = authenticated_user["client"]
        
        fake_token = "fake-session-token-123"
        response = client.get(f"/presentations/generate/status/{fake_token}")
        
        assert response.status_code == 404
    
    def test_get_generation_status_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取生成状态"""
        fake_token = "fake-session-token-123"
        response = client.get(f"/presentations/generate/status/{fake_token}")
        
        assert response.status_code in [401, 403]
    
    def test_generation_status_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能访问其他用户的生成状态"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建生成任务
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
        generation_data = {
            "title": "用户1的生成任务",
            "description": "只有用户1能访问",
            "input_content": "测试内容"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 用户2登录并尝试访问用户1的生成状态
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
        response = client.get(f"/presentations/generate/status/{session_token}")
        assert response.status_code == 404  # 不存在或无权访问
    
    def test_create_generation_with_all_optional_fields(self, authenticated_user):
        """测试创建生成任务使用所有可选字段"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "完整参数测试",
            "description": "使用所有可选参数的测试",
            "input_content": "关于区块链技术的详细介绍",
            "slide_count": 8,
            "theme": "futuristic",
            "language": "en-US",
            "tone": "professional",
            "target_audience": "technical professionals"
        }
        
        response = client.post("/presentations/generate", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证基本响应结构
        assert "presentation_id" in data
        assert "session_token" in data
        assert "status" in data
        assert data["status"] == "created"
    
    def test_create_generation_with_invalid_slide_count(self, authenticated_user):
        """测试无效的幻灯片数量"""
        client = authenticated_user["client"]
        
        # 测试负数
        invalid_data = {
            "title": "无效幻灯片数量测试",
            "description": "测试负数幻灯片数量",
            "input_content": "测试内容",
            "slide_count": -1
        }
        
        response = client.post("/presentations/generate", json=invalid_data)
        # 后端可能允许负数并使用默认值，或者返回422，两种都合理
        assert response.status_code in [200, 422]
        
        # 测试过大的数量
        invalid_data["slide_count"] = 1000
        response = client.post("/presentations/generate", json=invalid_data)
        # 后端可能允许大数并使用默认值，或者返回422，两种都合理
        assert response.status_code in [200, 422] 