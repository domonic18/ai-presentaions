"""
流式生成功能接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.streaming
class TestStreaming:
    """流式生成接口测试类"""
    
    def test_stream_generation_success(self, authenticated_user):
        """测试流式生成成功（验证流式响应格式）"""
        client = authenticated_user["client"]
        
        # 首先创建一个生成任务
        generation_data = {
            "title": "流式生成测试",
            "description": "测试流式生成功能",
            "input_content": "关于科技创新的简短介绍"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 开始流式生成
        stream_response = client.get(f"/presentations/generate/stream/{session_token}")
        
        # 验证流式响应
        assert stream_response.status_code == 200
        content_type = stream_response.headers.get("content-type")
        assert content_type.startswith("text/event-stream")
        assert stream_response.headers.get("cache-control") == "no-cache"
        assert stream_response.headers.get("connection") == "keep-alive"
        
        # 注：由于这是集成测试，我们只验证响应头和状态码
        # 实际的流式内容测试需要在单元测试中进行
    
    def test_stream_generation_with_ai_model_name(self, authenticated_user):
        """测试指定模型的流式生成"""
        client = authenticated_user["client"]
        
        # 获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        if models_data["text_models"]:
            selected_model = models_data["text_models"][0]["name"]
            
            # 创建生成任务，指定模型
            generation_data = {
                "title": "指定模型流式生成",
                "description": "测试指定模型的流式生成",
                "input_content": "关于人工智能的简介",
                "ai_model_name": selected_model
            }
            
            create_response = client.post("/presentations/generate", json=generation_data)
            assert create_response.status_code == 200
            session_token = create_response.json()["session_token"]
            
            # 开始流式生成
            stream_response = client.get(f"/presentations/generate/stream/{session_token}")
            
            assert stream_response.status_code == 200
            content_type = stream_response.headers.get("content-type")
            assert content_type.startswith("text/event-stream")
    
    def test_stream_generation_not_found(self, authenticated_user):
        """测试流式生成会话不存在"""
        client = authenticated_user["client"]
        
        fake_token = "fake-session-token-123"
        response = client.get(f"/presentations/generate/stream/{fake_token}")
        
        assert response.status_code == 404
    
    def test_stream_generation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时进行流式生成"""
        fake_token = "fake-session-token-123"
        response = client.get(f"/presentations/generate/stream/{fake_token}")
        
        # 可能返回401/403(未认证)或404(会话不存在)，都是合理的
        assert response.status_code in [401, 403, 404]
    
    def test_stream_generation_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能访问其他用户的流式生成"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1创建生成任务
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
            "title": "用户1的流式生成",
            "description": "只有用户1能访问",
            "input_content": "测试内容"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 用户2尝试访问用户1的流式生成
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
        response = client.get(f"/presentations/generate/stream/{session_token}")
        assert response.status_code == 404  # 不存在或无权访问
    
    def test_stream_generation_invalid_session(self, authenticated_user):
        """测试无效的session token格式"""
        client = authenticated_user["client"]
        
        # 测试各种无效格式
        invalid_tokens = [
            "",  # 空字符串
            "invalid-format",  # 无效格式
            "very-short",  # 太短
            " " * 100,  # 空格
            "session-with-special-chars!@#$%"  # 特殊字符
        ]
        
        for invalid_token in invalid_tokens:
            response = client.get(f"/presentations/generate/stream/{invalid_token}")
            # 应该返回404(会话不存在)、400(无效格式)或422(验证错误)
            assert response.status_code in [400, 404, 422], f"Token: {invalid_token}"
    
    def test_stream_generation_headers_validation(self, authenticated_user):
        """测试流式生成响应头的完整性"""
        client = authenticated_user["client"]
        
        # 创建生成任务
        generation_data = {
            "title": "响应头测试",
            "description": "测试流式生成的响应头",
            "input_content": "关于数据科学的简介"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 开始流式生成
        stream_response = client.get(f"/presentations/generate/stream/{session_token}")
        
        assert stream_response.status_code == 200
        
        # 验证必需的SSE响应头
        headers = stream_response.headers
        
        # Content-Type应该是text/event-stream
        content_type = headers.get("content-type")
        assert content_type.startswith("text/event-stream")
        
        # Cache-Control应该禁用缓存
        cache_control = headers.get("cache-control")
        assert cache_control == "no-cache"
        
        # Connection应该保持活跃
        connection = headers.get("connection")
        assert connection == "keep-alive"
        
        # 可能包含的其他头部
        if "x-accel-buffering" in headers:
            assert headers.get("x-accel-buffering") == "no"
    
    def test_stream_generation_multiple_sessions(self, authenticated_user):
        """测试同一用户的多个流式生成会话"""
        client = authenticated_user["client"]
        
        session_tokens = []
        
        # 创建多个生成任务
        for i in range(3):
            generation_data = {
                "title": f"多会话测试 {i+1}",
                "description": f"第{i+1}个会话",
                "input_content": f"关于主题{i+1}的介绍"
            }
            
            create_response = client.post("/presentations/generate", json=generation_data)
            assert create_response.status_code == 200
            session_tokens.append(create_response.json()["session_token"])
        
        # 验证每个会话都可以独立进行流式生成
        for i, session_token in enumerate(session_tokens):
            stream_response = client.get(f"/presentations/generate/stream/{session_token}")
            assert stream_response.status_code == 200, f"会话 {i+1} 失败"
            
            content_type = stream_response.headers.get("content-type")
            assert content_type.startswith("text/event-stream"), f"会话 {i+1} Content-Type 错误"
    
    def test_stream_generation_session_reuse(self, authenticated_user):
        """测试会话重复使用的行为"""
        client = authenticated_user["client"]
        
        # 创建生成任务
        generation_data = {
            "title": "会话重用测试",
            "description": "测试同一会话的多次访问",
            "input_content": "关于网络安全的介绍"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 第一次访问
        stream_response1 = client.get(f"/presentations/generate/stream/{session_token}")
        assert stream_response1.status_code == 200
        
        # 第二次访问同一会话（可能的行为：成功、404或409）
        stream_response2 = client.get(f"/presentations/generate/stream/{session_token}")
        # 根据实现可能有不同的行为，这里接受多种可能的状态码
        assert stream_response2.status_code in [200, 404, 409] 