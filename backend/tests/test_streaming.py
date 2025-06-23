"""
流式生成接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.streaming
class TestStreaming:
    """流式生成接口测试类"""
    
    def test_stream_generation_success(self, authenticated_user):
        """测试流式生成成功"""
        client = authenticated_user["client"]
        
        # 首先创建生成任务
        generation_data = {
            "title": "流式生成测试",
            "description": "测试流式接口",
            "input_content": "关于机器学习的入门介绍"
        }
        
        create_response = client.post("/generate/create", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 测试流式生成
        stream_response = client.get(f"/generate/stream/{session_token}")
        assert stream_response.status_code == 200
        
        # 验证响应头
        assert stream_response.headers.get("content-type") == "text/event-stream; charset=utf-8"
        assert "Cache-Control" in stream_response.headers
        assert "Connection" in stream_response.headers
    
    def test_stream_generation_with_ai_model_name(self, authenticated_user):
        """测试流式生成指定AI模型"""
        client = authenticated_user["client"]
        
        # 获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的文本模型，使用第一个进行测试
        if models_data["text_models"]:
            selected_model = models_data["text_models"][0]["name"]
            
            # 创建生成任务
            generation_data = {
                "title": "指定模型流式生成测试",
                "description": "测试指定模型的流式生成",
                "input_content": "关于深度学习的介绍"
            }
            
            create_response = client.post("/generate/create", json=generation_data)
            assert create_response.status_code == 200
            session_token = create_response.json()["session_token"]
            
            # 测试指定模型的流式生成
            stream_response = client.get(f"/generate/stream/{session_token}?ai_model_name={selected_model}")
            assert stream_response.status_code == 200
    
    def test_stream_generation_not_found(self, authenticated_user):
        """测试流式生成会话不存在"""
        client = authenticated_user["client"]
        
        fake_token = "fake-session-token-123"
        response = client.get(f"/generate/stream/{fake_token}")
        
        assert response.status_code == 404
    
    def test_stream_generation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时访问流式生成"""
        fake_token = "fake-session-token-123"
        response = client.get(f"/generate/stream/{fake_token}")
        
        assert response.status_code in [401, 403]
    
    def test_stream_generation_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能访问其他用户的流式生成会话"""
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
            "title": "用户1的流式生成任务",
            "description": "只有用户1能访问",
            "input_content": "测试内容"
        }
        
        create_response = client.post("/generate/create", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 用户2登录并尝试访问用户1的流式生成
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
        response = client.get(f"/generate/stream/{session_token}")
        assert response.status_code == 404  # 不存在或无权访问
    
    def test_stream_generation_invalid_session(self, authenticated_user):
        """测试无效的会话令牌"""
        client = authenticated_user["client"]
        
        # 使用明显无效的会话令牌
        invalid_token = "definitely-not-a-valid-session-token"
        response = client.get(f"/generate/stream/{invalid_token}")
        
        assert response.status_code == 404
    
    def test_stream_generation_headers_validation(self, authenticated_user):
        """测试流式生成的响应头验证"""
        client = authenticated_user["client"]
        
        # 创建生成任务
        generation_data = {
            "title": "响应头测试",
            "description": "验证流式响应的HTTP头",
            "input_content": "测试内容"
        }
        
        create_response = client.post("/generate/create", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 获取流式响应
        stream_response = client.get(f"/generate/stream/{session_token}")
        assert stream_response.status_code == 200
        
        # 验证必需的响应头
        headers = stream_response.headers
        assert "Cache-Control" in headers
        assert "Connection" in headers
        assert headers.get("content-type") == "text/event-stream; charset=utf-8"
        
        # 验证CORS头（如果配置了）
        if "Access-Control-Allow-Origin" in headers:
            assert headers.get("Access-Control-Allow-Origin") is not None
    
    def test_stream_generation_multiple_sessions(self, authenticated_user):
        """测试同一用户的多个流式生成会话"""
        client = authenticated_user["client"]
        
        # 创建第一个生成任务
        generation_data1 = {
            "title": "多会话测试1",
            "description": "第一个会话",
            "input_content": "第一个测试内容"
        }
        
        create_response1 = client.post("/generate/create", json=generation_data1)
        assert create_response1.status_code == 200
        session_token1 = create_response1.json()["session_token"]
        
        # 创建第二个生成任务
        generation_data2 = {
            "title": "多会话测试2",
            "description": "第二个会话",
            "input_content": "第二个测试内容"
        }
        
        create_response2 = client.post("/generate/create", json=generation_data2)
        assert create_response2.status_code == 200
        session_token2 = create_response2.json()["session_token"]
        
        # 验证两个会话都可以正常访问
        stream_response1 = client.get(f"/generate/stream/{session_token1}")
        stream_response2 = client.get(f"/generate/stream/{session_token2}")
        
        assert stream_response1.status_code == 200
        assert stream_response2.status_code == 200
        assert session_token1 != session_token2
    
    def test_stream_generation_session_reuse(self, authenticated_user):
        """测试会话重复使用的行为"""
        client = authenticated_user["client"]
        
        # 创建生成任务
        generation_data = {
            "title": "会话重用测试",
            "description": "测试同一会话的多次访问",
            "input_content": "关于网络安全的介绍"
        }
        
        create_response = client.post("/generate/create", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 第一次访问
        stream_response1 = client.get(f"/generate/stream/{session_token}")
        assert stream_response1.status_code == 200
        
        # 第二次访问同一会话（可能的行为：成功、404或409）
        stream_response2 = client.get(f"/generate/stream/{session_token}")
        # 根据实现可能有不同的行为，这里接受多种可能的状态码
        assert stream_response2.status_code in [200, 404, 409] 