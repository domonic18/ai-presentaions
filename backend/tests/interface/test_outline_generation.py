"""
大纲生成功能接口集成测试
专门测试 /generate/outline 接口的基本功能
不包含实际大模型交互，确保测试快速稳定
"""

import pytest
import requests


@pytest.mark.integration
@pytest.mark.outline
class TestOutlineGenerationInterface:
    """大纲生成功能接口测试类"""
    
    def test_generate_outline_basic(self, authenticated_user):
        """测试生成大纲基本功能"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "基础测试演示",
            "description": "测试大纲生成接口的基本功能",
            "input_content": "这是一个基础的测试内容，用于验证大纲生成接口的基本功能。",
            "slide_count": 3,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30  # 缩短超时时间
        )
        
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
            assert item["slide_index"] == i  # 验证索引连续性
            assert isinstance(item["title"], str)
            assert isinstance(item["points"], list)
            assert isinstance(item["needs_image"], bool)
            assert isinstance(item["slide_type"], int)
            
            # 验证标题不为空
            assert len(item["title"].strip()) > 0
            
            # 验证幻灯片类型在合理范围内
            assert 1 <= item["slide_type"] <= 9

    def test_generate_outline_minimal_data(self, authenticated_user):
        """测试最小数据生成大纲"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "简单测试",
            "description": "最小数据测试",
            "input_content": "简单的测试内容，用于验证系统能够处理最基本的输入。"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证基本结构
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        assert data["status"] == "success"
        
        # 使用默认值生成的大纲应该有内容
        outline = data["outline"]
        assert len(outline) > 0

    def test_generate_outline_invalid_data(self, authenticated_user):
        """测试无效数据的处理"""
        token = authenticated_user["token"]
        
        # 测试缺少必要字段
        invalid_data = {
            "description": "缺少标题的测试"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=invalid_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )
        
        assert response.status_code == 422  # 验证错误

    def test_generate_outline_unauthorized(self):
        """测试未授权访问"""
        outline_data = {
            "title": "测试标题",
            "description": "测试描述",
            "input_content": "测试内容"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            timeout=30
        )
        
        assert response.status_code == 403  # 禁止访问（未授权）

    def test_generate_outline_with_ai_model_fallback(self, authenticated_user):
        """测试AI模型回退机制 - 当AI服务不可用时应返回默认大纲"""
        token = authenticated_user["token"]
        
        outline_data = {
            "title": "测试AI模型回退",
            "description": "测试当AI服务不可用时的回退机制",
            "input_content": "这是一个测试内容，用于验证系统在AI服务不可用时能够提供默认的大纲结构。",
            "slide_count": 6,
            "theme": "business",
            "language": "zh-CN"
        }
        
        response = requests.post(
            "http://localhost:8000/api/v1/generate/outline",
            json=outline_data,
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )
        
        # 即使AI服务不可用，也应该返回成功的响应和默认大纲
        assert response.status_code == 200
        data = response.json()
        
        assert "outline" in data
        assert "slide_count" in data
        assert "status" in data
        assert data["status"] == "success"
        
        # 验证默认大纲的结构
        outline = data["outline"]
        assert len(outline) > 0
        assert len(outline) <= outline_data["slide_count"]
        
        # 每个大纲项都应该有必要的字段
        for item in outline:
            assert "title" in item
            assert "points" in item
            assert "needs_image" in item
            assert "slide_type" in item
    
    def test_generate_outline_with_ai_model_parameter(self, authenticated_user):
        """测试指定AI模型参数（不实际调用AI）"""
        client = authenticated_user["client"]
        
        # 首先获取可用模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的文本模型，使用第一个进行测试
        if models_data.get("text_models"):
            selected_model = models_data["text_models"][0]["name"]
            
            outline_data = {
                "title": "接口参数测试",
                "description": "测试指定AI模型参数的接口功能",
                "input_content": "这是一个测试内容，用于验证接口能够正确接收和处理ai_model_name参数。",
                "slide_count": 3,
                "theme": "academic",
                "language": "zh-CN",
                "ai_model_name": selected_model
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert "outline" in data
            assert data["status"] == "success"
            assert len(data["outline"]) > 0
    
    def test_generate_outline_different_parameters(self, authenticated_user):
        """测试不同参数组合"""
        client = authenticated_user["client"]
        
        test_cases = [
            {
                "language": "zh-CN",
                "theme": "business",
                "slide_count": 3
            },
            {
                "language": "en-US", 
                "theme": "academic",
                "slide_count": 5
            }
        ]
        
        for case in test_cases:
            outline_data = {
                "title": f"参数测试 - {case['language']}",
                "description": f"测试{case['theme']}主题",
                "input_content": "测试不同参数组合的处理能力。",
                "slide_count": case["slide_count"],
                "theme": case["theme"],
                "language": case["language"]
            }
            
            response = client.post("/generate/outline", json=outline_data)
            
            assert response.status_code == 200
            data = response.json()
            assert "outline" in data
            assert len(data["outline"]) > 0
    
    def test_generate_outline_edge_cases(self, authenticated_user):
        """测试边界情况"""
        client = authenticated_user["client"]
        
        # 测试最小slide_count
        outline_data = {
            "title": "边界测试",
            "description": "测试最小幻灯片数量",
            "input_content": "测试内容",
            "slide_count": 3,  # 最小值
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "outline" in data
        
        # 测试最大slide_count  
        outline_data["slide_count"] = 20  # 最大值
        outline_data["title"] = "边界测试 - 最大数量"
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "outline" in data
    
    def test_generate_outline_response_format(self, authenticated_user):
        """测试响应格式一致性"""
        client = authenticated_user["client"]
        
        outline_data = {
            "title": "格式测试",
            "description": "测试响应格式",
            "input_content": "验证响应格式的一致性。",
            "slide_count": 4,
            "language": "zh-CN"
        }
        
        response = client.post("/generate/outline", json=outline_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证必需字段
        required_fields = ["outline", "slide_count", "status"]
        for field in required_fields:
            assert field in data, f"响应应该包含字段: {field}"
        
        # 验证大纲项格式
        outline = data["outline"]
        for item in outline:
            required_item_fields = ["title", "points", "needs_image", "slide_type"]
            for field in required_item_fields:
                assert field in item, f"大纲项应该包含字段: {field}" 