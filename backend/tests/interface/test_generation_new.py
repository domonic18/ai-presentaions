"""
重构后的AI生成功能接口集成测试 - Presenton架构
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
class TestGenerationNew:
    """重构后的AI生成功能接口测试类"""
    
    def test_create_generation_data_success(self, authenticated_user):
        """测试创建AI生成数据任务成功"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "AI生成测试幻灯片",
            "input_content": "关于人工智能的介绍",
            "slide_count": 5,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/data", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构 - 新架构不再使用session_token
        assert "presentation_id" in data
        assert "status" in data
        
        # 验证数据类型和值
        assert isinstance(data["presentation_id"], str)
        assert data["status"] == "created"
        
        # 验证UUID格式（简单验证）
        assert len(data["presentation_id"]) == 36  # UUID长度
    
    def test_create_generation_data_with_ai_model_name(self, authenticated_user):
        """测试创建AI生成数据任务并指定模型"""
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
                "input_content": "关于机器学习的介绍",
                "slide_count": 3,
                "theme": "academic",
                "language": "zh-CN",
                "ai_model_name": selected_model
            }
            
            response = client.post("/generate/data", json=generation_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert "presentation_id" in data
            assert "status" in data
            assert data["status"] == "created"
    
    def test_create_generation_data_minimal(self, authenticated_user):
        """测试最小参数创建生成数据任务"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "最小参数测试",
            "input_content": "简单的测试内容"
        }
        
        response = client.post("/generate/data", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "presentation_id" in data
        assert "status" in data
    
    def test_create_generation_data_invalid_data(self, authenticated_user):
        """测试创建生成数据任务时传入无效数据"""
        client = authenticated_user["client"]
        
        invalid_data = {
            "title": "",  # 空标题应该失败
            "input_content": "测试无效数据"
        }
        
        response = client.post("/generate/data", json=invalid_data)
        assert response.status_code == 422  # 验证错误
    
    def test_create_generation_data_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建生成数据任务"""
        generation_data = {
            "title": "未认证用户测试",
            "input_content": "测试内容"
        }
        
        response = client.post("/generate/data", json=generation_data)
        assert response.status_code in [401, 403]
    
    def test_stream_generation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时访问流式生成"""
        response = client.get("/generate/stream?presentation_id=fake-id")
        assert response.status_code in [401, 403, 422]  # 未认证或参数错误
    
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
            "ai_model_name": "GPT-4o"
        }
        
        response = client.post("/generate/title", json=title_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "title" in data
        assert "slide_titles" in data
        assert "status" in data
        
        # 验证数据类型
        assert isinstance(data["title"], str)
        assert isinstance(data["slide_titles"], list)
        assert data["status"] == "completed"
    
    def test_generate_title_not_found(self, authenticated_user):
        """测试生成标题时演示文稿不存在"""
        client = authenticated_user["client"]
        
        title_data = {
            "presentation_id": "fake-presentation-id",
            "ai_model_name": "GPT-4o"
        }
        
        response = client.post("/generate/title", json=title_data)
        assert response.status_code == 404
    
    def test_generate_title_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成标题"""
        title_data = {
            "presentation_id": "fake-presentation-id",
            "ai_model_name": "GPT-4o"
        }
        
        response = client.post("/generate/title", json=title_data)
        assert response.status_code in [401, 403]
    
    def test_generate_image_success(self, authenticated_user):
        """测试生成图片成功"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "一个美丽的风景",
            "ai_model_name": "DALL-E"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        # 注意：实际的图片生成可能需要外部API，这里只测试接口结构
        if response.status_code == 200:
            data = response.json()
            # 验证响应结构（如果成功）
            assert isinstance(data, dict)
        else:
            # 如果失败，应该返回适当的错误码
            assert response.status_code in [500, 503]  # 服务错误或不可用
    
    def test_generate_image_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成图片"""
        image_data = {
            "prompt": "测试图片",
            "ai_model_name": "DALL-E"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code in [401, 403]

    def test_generate_outline_success(self, authenticated_user):
        """测试大纲生成成功"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "AI技术发展趋势",
            "input_content": "深入分析人工智能技术的发展现状和未来趋势。人工智能技术在近年来得到了快速发展，从机器学习到深度学习，从自然语言处理到计算机视觉，AI技术正在改变我们的生活和工作方式。",
            "slide_count": 5,
            "theme": "technology",
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        
        # 验证数据类型和值
        assert isinstance(data["outline"], list)
        assert isinstance(data["slide_count"], int)
        assert data["status"] == "success"
        
        # 验证大纲内容
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 验证每个大纲项的结构
        for i, item in enumerate(outline):
            assert "slide_index" in item
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item
            
            assert isinstance(item["slide_index"], int)
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list)
            assert isinstance(item["needs_image"], bool)
            assert isinstance(item["slide_type"], int)
            
            # 验证标题不为空
            assert len(item["title"].strip()) > 0
            
            # 验证幻灯片类型在合理范围内
            assert 1 <= item["slide_type"] <= 9

    def test_generate_outline_unauthorized(self, client: HTTPTestClient):
        """测试未授权的大纲生成请求"""
        outline_data = {
            "title": "测试标题",
            "input_content": "测试内容"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        assert response.status_code in [401, 403] 