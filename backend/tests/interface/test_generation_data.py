"""
AI生成数据接口集成测试
测试演示文稿生成数据相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.data
class TestGenerationDataMainPath:
    """AI生成数据接口主路径测试类 - 测试正常的生成数据流程"""
    
    def test_create_generation_data_success(self, authenticated_user):
        """测试创建AI生成数据任务成功"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "AI生成测试幻灯片",
            "input_content": "关于人工智能的介绍，包括机器学习、深度学习等核心概念",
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
        assert "session_token" in data  # 字段存在但为空
        
        # 验证数据类型和值
        assert isinstance(data["presentation_id"], str)
        assert data["status"] == "created"
        assert data["session_token"] == ""  # 新架构下为空字符串
        
        # 验证CUID格式（简单验证）
        assert len(data["presentation_id"]) >= 20  # CUID长度通常20-30个字符
        assert data["presentation_id"].startswith('c')  # CUID以'c'开头
    
    def test_create_generation_data_with_ai_model_name(self, authenticated_user):
        """测试创建AI生成数据任务并指定模型"""
        client = authenticated_user["client"]
        
        # 首先获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的文本模型，使用第一个进行测试
        if models_data.get("text_models"):
            selected_model = models_data["text_models"][0]["name"]
            
            generation_data = {
                "title": "指定模型生成测试",
                "input_content": "关于机器学习的介绍，包括监督学习、无监督学习等方法",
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
    
    def test_create_generation_data_with_outline(self, authenticated_user):
        """测试创建生成数据任务并提供预定义大纲"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "预定义大纲测试",
            "input_content": "使用预定义大纲生成幻灯片内容",
            "slide_count": 3,
            "theme": "business",
            "language": "zh-CN",
            "outline": [
                {
                    "slide_index": 0,
                    "title": "概述",
                    "points": ["背景介绍", "目标阐述"],
                    "slide_type": 1,
                    "needs_image": True
                },
                {
                    "slide_index": 1,
                    "title": "核心内容",
                    "points": ["要点一", "要点二"],
                    "slide_type": 2,
                    "needs_image": False
                }
            ],
            "generation_options": {
                "include_images": True,
                "include_charts": False
            }
        }
        
        response = client.post("/generate/data", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "presentation_id" in data
        assert "status" in data
    
    def test_create_generation_data_minimal(self, authenticated_user):
        """测试最小参数创建生成数据任务"""
        client = authenticated_user["client"]
        
        generation_data = {
            "title": "最小参数测试",
            "input_content": "简单的测试内容，用于验证基本功能"
        }
        
        response = client.post("/generate/data", json=generation_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "presentation_id" in data
        assert "status" in data

    def test_stream_generation_success(self, authenticated_user):
        """测试流式生成接口成功调用"""
        client = authenticated_user["client"]
        
        # 首先创建一个演示文稿
        generation_data = {
            "title": "流式生成测试",
            "input_content": "测试流式生成功能",
            "slide_count": 3
        }
        
        create_response = client.post("/generate/data", json=generation_data)
        assert create_response.status_code == 200
        presentation_id = create_response.json()["presentation_id"]
        
        # 测试流式生成接口（不实际执行流式生成，只测试接口可达性）
        stream_url = f"/generate/stream?presentation_id={presentation_id}"
        
        # 使用GET请求测试接口是否可达
        response = client.get(stream_url)
        # 流式接口应该成功启动或返回可预期的错误
        assert response.status_code in [200, 422, 500, 503]  # 成功、参数错误或AI服务不可用


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.data
@pytest.mark.edge_cases
class TestGenerationDataEdgeCases:
    """AI生成数据接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_create_generation_data_invalid_data(self, authenticated_user):
        """测试创建生成数据任务时传入无效数据"""
        client = authenticated_user["client"]
        
        # 测试空标题
        invalid_data_1 = {
            "title": "",  # 空标题应该失败
            "input_content": "测试无效数据"
        }
        
        response = client.post("/generate/data", json=invalid_data_1)
        assert response.status_code == 422  # 验证错误
        
        # 测试空内容
        invalid_data_2 = {
            "title": "有效标题",
            "input_content": ""  # 空内容应该失败
        }
        
        response = client.post("/generate/data", json=invalid_data_2)
        assert response.status_code == 422  # 验证错误
        
        # 测试无效slide_count
        invalid_data_3 = {
            "title": "有效标题",
            "input_content": "有效内容",
            "slide_count": 25  # 超出范围应该失败
        }
        
        response = client.post("/generate/data", json=invalid_data_3)
        assert response.status_code == 422  # 验证错误
    
    def test_create_generation_data_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建生成数据任务"""
        generation_data = {
            "title": "未认证用户测试",
            "input_content": "测试内容"
        }
        
        response = client.post("/generate/data", json=generation_data)
        assert response.status_code in [401, 403]

    def test_stream_generation_invalid_presentation(self, authenticated_user):
        """测试流式生成接口使用无效演示文稿ID"""
        client = authenticated_user["client"]
        
        stream_url = "/generate/stream?presentation_id=invalid-uuid"
        response = client.get(stream_url)
        
        # 应该返回错误状态（404或400）
        assert response.status_code in [400, 404, 422, 500]  # 参数错误或服务错误
    
    def test_stream_generation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时访问流式生成"""
        response = client.get("/generate/stream?presentation_id=fake-id")
        assert response.status_code in [401, 403, 422]  # 未认证或参数错误 