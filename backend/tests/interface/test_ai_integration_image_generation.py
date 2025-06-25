"""
图片生成接口集成测试
专门测试 /generate/image 接口的基本功能
包含各种图片生成场景和边界情况测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.image_generation
class TestImageGenerationInterface:
    """图片生成接口集成测试类"""
    
    def test_generate_image_success(self, authenticated_user):
        """测试图片生成成功"""
        client = authenticated_user["client"]
        
        # 测试基本图片生成
        request_data = {
            "prompt": "一个现代化的办公室，明亮的灯光，简洁的设计",
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "image_url" in data
        assert "prompt" in data
        assert "model" in data
        assert "status" in data
        
        # 验证数据类型
        assert isinstance(data["prompt"], str)
        assert data["status"] in ["success", "no_result"]
        
        # 验证图片URL（可能为None或有效URL）
        if data["image_url"]:
            assert isinstance(data["image_url"], str)
            assert len(data["image_url"]) > 0

    def test_generate_image_with_model_specified(self, authenticated_user):
        """测试指定AI模型生成图片"""
        client = authenticated_user["client"]
        
        # 首先获取可用的图像模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的图像模型，使用第一个进行测试
        if models_data.get("image_models"):
            selected_model = models_data["image_models"][0]["name"]
            
            request_data = {
                "prompt": "一个漂亮的风景画，有山有水",
                "ai_model_name": selected_model,
                "quality": "standard",
                "size": "1024x1024"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200
            data = response.json()
            
            # 验证响应结构
            assert "image_url" in data
            assert "status" in data
            assert data["model"] == selected_model or data["model"] is None

    def test_generate_image_different_qualities(self, authenticated_user):
        """测试不同质量的图片生成"""
        client = authenticated_user["client"]
        
        qualities = ["standard", "hd"]
        
        for quality in qualities:
            request_data = {
                "prompt": f"测试{quality}质量的图片",
                "quality": quality,
                "size": "1024x1024"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200, f"质量 {quality} 测试失败"
            data = response.json()
            
            assert "image_url" in data
            assert "status" in data
            assert data["status"] in ["success", "no_result"]

    def test_generate_image_different_sizes(self, authenticated_user):
        """测试不同尺寸的图片生成"""
        client = authenticated_user["client"]
        
        sizes = ["256x256", "512x512", "1024x1024", "1792x1024", "1024x1792"]
        
        for size in sizes:
            request_data = {
                "prompt": f"测试{size}尺寸的图片",
                "quality": "standard",
                "size": size
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200, f"尺寸 {size} 测试失败"
            data = response.json()
            
            assert "image_url" in data
            assert "status" in data

    def test_generate_image_various_prompts(self, authenticated_user):
        """测试不同类型的图片提示词"""
        client = authenticated_user["client"]
        
        test_prompts = [
            "一个简约的logo设计",
            "商务演示背景图",
            "科技风格的插图",
            "数据可视化图表背景",
            "公司团队合作场景"
        ]
        
        for prompt in test_prompts:
            request_data = {
                "prompt": prompt,
                "quality": "standard",
                "size": "1024x1024"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200, f"提示词 '{prompt}' 测试失败"
            data = response.json()
            
            assert "image_url" in data
            assert "status" in data
            assert data["prompt"] == prompt

    def test_generate_image_chinese_prompts(self, authenticated_user):
        """测试中文提示词的图片生成"""
        client = authenticated_user["client"]
        
        chinese_prompts = [
            "中式风格的办公室设计",
            "现代化的会议室，有大屏幕",
            "团队协作的工作场景",
            "科技公司的前台大厅"
        ]
        
        for prompt in chinese_prompts:
            request_data = {
                "prompt": prompt,
                "quality": "standard",
                "size": "1024x1024"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200, f"中文提示词 '{prompt}' 测试失败"
            data = response.json()
            
            assert "image_url" in data
            assert "status" in data

    def test_generate_image_empty_prompt(self, authenticated_user):
        """测试空提示词的处理"""
        client = authenticated_user["client"]
        
        request_data = {
            "prompt": "",
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        # 空提示词可能被处理或拒绝，都是合理的
        if response.status_code == 200:
            # 如果成功处理，验证响应内容
            data = response.json()
            assert "status" in data
        else:
            # 如果被拒绝，应该是4xx或5xx错误
            assert response.status_code in [400, 422, 500], "空提示词被拒绝"

    def test_generate_image_invalid_parameters(self, authenticated_user):
        """测试无效参数的处理"""
        client = authenticated_user["client"]
        
        # 测试无效质量
        request_data = {
            "prompt": "测试图片",
            "quality": "invalid_quality",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        # 系统应该处理无效参数，可能使用默认值或返回错误
        assert response.status_code in [200, 400, 422]
        
        # 测试无效尺寸
        request_data = {
            "prompt": "测试图片",
            "quality": "standard",
            "size": "invalid_size"
        }
        
        response = client.post("/generate/image", json=request_data)
        # 系统应该处理无效参数
        assert response.status_code in [200, 400, 422]

    def test_generate_image_long_prompt(self, authenticated_user):
        """测试超长提示词的处理"""
        client = authenticated_user["client"]
        
        # 创建一个很长的提示词
        long_prompt = "这是一个很长的图片描述。" * 100  # 大约1000个字符
        
        request_data = {
            "prompt": long_prompt,
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        # 系统应该能处理长提示词，可能截断或返回错误
        assert response.status_code in [200, 400, 422]
        
        if response.status_code == 200:
            data = response.json()
            assert "image_url" in data
            assert "status" in data

    def test_generate_image_special_characters(self, authenticated_user):
        """测试包含特殊字符的提示词"""
        client = authenticated_user["client"]
        
        special_prompt = "测试图片！@#￥%……&*（）？，。、；''""【】"
        
        request_data = {
            "prompt": special_prompt,
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "image_url" in data
        assert "status" in data
        assert data["prompt"] == special_prompt

    def test_generate_image_unauthorized(self, client: HTTPTestClient):
        """测试未授权访问"""
        request_data = {
            "prompt": "测试图片",
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        assert response.status_code in [401, 403]  # 未授权或禁止访问

    def test_generate_image_missing_prompt(self, authenticated_user):
        """测试缺少提示词参数"""
        client = authenticated_user["client"]
        
        request_data = {
            "quality": "standard",
            "size": "1024x1024"
            # 缺少prompt参数
        }
        
        response = client.post("/generate/image", json=request_data)
        assert response.status_code == 422  # 验证错误

    def test_generate_image_response_format(self, authenticated_user):
        """测试图片生成响应格式的完整性"""
        client = authenticated_user["client"]
        
        request_data = {
            "prompt": "响应格式测试图片",
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证必需字段
        required_fields = ["image_url", "prompt", "model", "status"]
        for field in required_fields:
            assert field in data, f"响应缺少必需字段: {field}"
        
        # 验证字段类型
        assert isinstance(data["prompt"], str), "prompt应该是字符串"
        assert data["status"] in ["success", "no_result"], "status应该是有效值"
        
        # 如果有图片URL，应该是字符串
        if data["image_url"] is not None:
            assert isinstance(data["image_url"], str), "image_url应该是字符串或None"
            assert len(data["image_url"]) > 0, "image_url如果不为None，不应为空字符串"

    def test_generate_image_with_all_parameters(self, authenticated_user):
        """测试包含所有参数的图片生成"""
        client = authenticated_user["client"]
        
        # 获取可用的图像模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        selected_model = None
        if models_data.get("image_models"):
            selected_model = models_data["image_models"][0]["name"]
        
        request_data = {
            "prompt": "完整参数测试图片，包含所有可用参数",
            "ai_model_name": selected_model,
            "quality": "hd",
            "size": "1024x1024",
            "theme_prompt": "modern minimalist design"
        }
        
        response = client.post("/generate/image", json=request_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "image_url" in data
        assert "status" in data
        assert data["prompt"] == request_data["prompt"]
        
        # 如果指定了模型，验证模型信息
        if selected_model:
            assert data["model"] == selected_model or data["model"] is None

    def test_generate_image_with_theme_prompt(self, authenticated_user):
        """测试主题风格提示词功能"""
        client = authenticated_user["client"]
        
        # 测试不同的主题风格
        theme_tests = [
            {
                "prompt": "一个现代化的办公室",
                "theme_prompt": "professional business presentation",
                "description": "专业商务风格"
            },
            {
                "prompt": "科技创新的场景",
                "theme_prompt": "futuristic technology style",
                "description": "未来科技风格"
            },
            {
                "prompt": "教育培训环境",
                "theme_prompt": "academic educational setting",
                "description": "学术教育风格"
            }
        ]
        
        for test_case in theme_tests:
            request_data = {
                "prompt": test_case["prompt"],
                "theme_prompt": test_case["theme_prompt"],
                "quality": "standard",
                "size": "1024x1024"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            assert response.status_code == 200, f"主题风格测试失败: {test_case['description']}"
            data = response.json()
            
            assert "image_url" in data
            assert "status" in data
            assert data["prompt"] == test_case["prompt"] 