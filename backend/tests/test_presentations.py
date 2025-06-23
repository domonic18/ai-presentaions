"""
幻灯片管理接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.presentations
class TestPresentations:
    """幻灯片接口集成测试类"""
    
    def test_get_presentations_success(self, authenticated_user):
        """测试获取用户幻灯片列表成功"""
        client = authenticated_user["client"]
        
        response = client.get("/presentations")
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data
        assert isinstance(data["data"], list)
        
        pagination = data["pagination"]
        assert "total" in pagination
        assert "page" in pagination
        assert "limit" in pagination
        assert "total_pages" in pagination
    
    def test_get_presentations_with_pagination(self, authenticated_user):
        """测试幻灯片列表分页"""
        client = authenticated_user["client"]
        
        # 通过API创建多个幻灯片
        for i in range(5):
            presentation_data = {
                "title": f"测试幻灯片 {i+1}",
                "description": f"描述 {i+1}"
            }
            create_response = client.post("/presentations", json=presentation_data)
            assert create_response.status_code == 201
        
        # 测试分页
        response = client.get("/presentations?page=1&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        pagination = data["pagination"]
        assert pagination["total"] == 5
        assert pagination["page"] == 1
        assert pagination["limit"] == 3
        assert len(data["data"]) == 3
    
    def test_get_presentations_with_search(self, authenticated_user):
        """测试幻灯片列表搜索"""
        client = authenticated_user["client"]
        
        # 通过API创建测试幻灯片
        react_data = {
            "title": "React教程",
            "description": "前端开发教程"
        }
        python_data = {
            "title": "Python基础",
            "description": "后端开发教程"
        }
        
        react_response = client.post("/presentations", json=react_data)
        python_response = client.post("/presentations", json=python_data)
        
        assert react_response.status_code == 201
        assert python_response.status_code == 201
        
        # 测试搜索
        response = client.get("/presentations?search=React")
        
        assert response.status_code == 200
        data = response.json()
        pagination = data["pagination"]
        assert pagination["total"] == 1
        assert data["data"][0]["title"] == "React教程"
    
    def test_get_presentations_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取幻灯片列表"""
        response = client.get("/presentations")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
    
    def test_get_presentation_detail_success(self, authenticated_user):
        """测试获取幻灯片详情成功"""
        client = authenticated_user["client"]
        
        # 首先创建一个幻灯片
        presentation_data = {
            "title": "详情测试幻灯片",
            "description": "用于测试详情接口",
            "theme_id": "business"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        created_data = create_response.json()
        presentation_id = created_data["id"]
        
        # 获取幻灯片详情
        detail_response = client.get(f"/presentations/{presentation_id}")
        
        assert detail_response.status_code == 200
        detail_data = detail_response.json()
        
        # 验证响应结构
        assert "presentation" in detail_data
        assert "slides" in detail_data
        
        # 验证presentation信息
        presentation_info = detail_data["presentation"]
        assert presentation_info["id"] == presentation_id
        assert presentation_info["title"] == "详情测试幻灯片"
        assert presentation_info["description"] == "用于测试详情接口"
        assert presentation_info["theme_settings"] is not None
        assert presentation_info["theme_settings"]["name"] == "business"
        assert "created_at" in presentation_info
        assert "updated_at" in presentation_info
        
        # 验证slides列表
        slides_info = detail_data["slides"]
        assert isinstance(slides_info, list)
        # 新创建的presentation可能没有slides，所以这里不强制要求slides存在
    
    def test_get_presentation_detail_not_found(self, authenticated_user):
        """测试获取不存在的幻灯片详情"""
        client = authenticated_user["client"]
        
        # 使用一个不存在的UUID
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/presentations/{fake_id}")
        
        assert response.status_code == 404
    
    def test_get_presentation_detail_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取幻灯片详情"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/presentations/{fake_id}")
        
        # 应该返回401或403
        assert response.status_code in [401, 403]
    
    def test_get_presentation_detail_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能访问其他用户的幻灯片"""
        # 为两个用户分别创建认证客户端
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录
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
        
        # 用户2登录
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
        
        # 用户1创建幻灯片
        client.set_auth_token(token1)
        presentation_data = {
            "title": "用户1的私有幻灯片",
            "description": "只有用户1能访问"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 用户2尝试访问用户1的幻灯片，应该失败
        client.set_auth_token(token2)
        response = client.get(f"/presentations/{presentation_id}")
        assert response.status_code == 404  # 不存在或无权访问
    
    def test_create_presentation_success(self, authenticated_user):
        """测试创建幻灯片成功"""
        client = authenticated_user["client"]
        user = authenticated_user["user"]
        
        presentation_data = {
            "title": "我的第一个幻灯片",
            "description": "这是一个测试幻灯片",
            "theme_id": "professional"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()

        # 验证响应数据
        assert data["title"] == presentation_data["title"]
        assert data["description"] == presentation_data["description"]
        assert data["theme_id"] == presentation_data["theme_id"]
        assert "id" in data
        assert data["user_id"] == user["id"]
    
    def test_create_presentation_minimal(self, authenticated_user):
        """测试最小参数创建幻灯片"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "简单幻灯片"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == presentation_data["title"]
        assert data["description"] == ""
        assert data["theme_id"] is None
    
    def test_create_presentation_with_theme(self, authenticated_user):
        """测试指定主题创建幻灯片"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "商务幻灯片",
            "description": "商务展示用",
            "theme_id": "business-pro"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["theme_id"] == "business-pro"
    
    def test_create_presentation_invalid_title(self, authenticated_user):
        """测试无效标题创建幻灯片"""
        client = authenticated_user["client"]
        
        # 测试缺少必需的title字段
        presentation_data = {
            "description": "测试描述"
            # title字段缺失
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 422  # 验证错误
    
    def test_create_presentation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建幻灯片"""
        presentation_data = {
            "title": "未授权测试",
            "description": "这应该失败"
        }
        
        response = client.post("/presentations", json=presentation_data)
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]


@pytest.mark.integration 
@pytest.mark.presentations
@pytest.mark.models
class TestPresentationModels:
    """AI模型相关接口测试类"""
    
    def test_get_available_models_success(self, authenticated_user):
        """测试获取可用AI模型列表成功"""
        client = authenticated_user["client"]

        response = client.get("/models")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "text_models" in data
        assert "image_models" in data
        assert "embedding_models" in data
        assert "defaults" in data
        
        # 验证数据类型
        assert isinstance(data["text_models"], list)
        assert isinstance(data["image_models"], list)
        assert isinstance(data["embedding_models"], list)
        assert isinstance(data["defaults"], dict)
        
        # 如果有模型配置，验证模型信息结构
        if data["text_models"]:
            text_model = data["text_models"][0]
            assert "name" in text_model
            assert "provider" in text_model
            assert "description" in text_model
            assert "enabled" in text_model
            # 确保API密钥不会暴露给客户端
            assert "api_key" not in text_model
            assert "base_url" not in text_model
        
        if data["image_models"]:
            image_model = data["image_models"][0]
            assert "name" in image_model
            assert "provider" in image_model
            assert "description" in image_model
            assert "enabled" in image_model
            # 确保API密钥不会暴露给客户端
            assert "api_key" not in image_model
            assert "base_url" not in image_model
    
    def test_get_available_models_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取模型列表"""
        response = client.get("/models")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
    
    def test_models_response_structure(self, authenticated_user):
        """测试模型响应结构的完整性"""
        client = authenticated_user["client"]
        
        response = client.get("/models")
        assert response.status_code == 200
        data = response.json()
        
        # 验证每个模型类型都是列表
        for model_type in ["text_models", "image_models", "embedding_models"]:
            assert isinstance(data[model_type], list)
            
            # 验证每个模型的字段
            for model in data[model_type]:
                required_fields = ["name", "provider", "description", "enabled"]
                for field in required_fields:
                    assert field in model, f"模型 {model.get('name', 'unknown')} 缺少字段 {field}"
                
                # 验证字段类型
                assert isinstance(model["name"], str)
                assert isinstance(model["provider"], str) 
                assert isinstance(model["description"], str)
                assert isinstance(model["enabled"], bool)
        
        # 验证默认配置结构
        defaults = data["defaults"]
        if defaults:
            # 如果有默认配置，应该包含相应的模型名称
            for key in ["text_model", "image_model", "embedding_model"]:
                if key in defaults:
                    assert isinstance(defaults[key], str)


@pytest.mark.integration
@pytest.mark.presentations 
@pytest.mark.generation
class TestPresentationGeneration:
    """AI生成相关接口测试类"""
    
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
            "title": "状态测试幻灯片",
            "description": "测试生成状态查询",
            "input_content": "测试内容"
        }
        
        create_response = client.post("/presentations/generate", json=generation_data)
        assert create_response.status_code == 200
        session_token = create_response.json()["session_token"]
        
        # 查询生成状态
        status_response = client.get(f"/presentations/generate/status/{session_token}")
        
        assert status_response.status_code == 200
        status_data = status_response.json()
        
        # 验证状态响应结构
        assert "session_token" in status_data
        assert "status" in status_data
        assert "user_id" in status_data
        assert "presentation_id" in status_data
        
        assert status_data["session_token"] == session_token
    
    def test_get_generation_status_not_found(self, authenticated_user):
        """测试获取不存在的生成状态"""
        client = authenticated_user["client"]
        
        # 使用不存在的session token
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


@pytest.mark.integration
@pytest.mark.presentations
@pytest.mark.streaming
class TestPresentationStreaming:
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
        assert stream_response.headers.get("content-type") == "text/event-stream"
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
            assert stream_response.headers.get("content-type") == "text/event-stream"
    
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