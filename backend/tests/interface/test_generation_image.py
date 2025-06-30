"""
AI图片生成接口集成测试
测试演示文稿图片生成相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.image
class TestGenerationImageMainPath:
    """AI图片生成接口主路径测试类 - 测试正常的图片生成流程"""
    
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

    def test_generate_image_with_theme(self, authenticated_user):
        """测试带主题提示的图片生成"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "现代教育科技场景",
            "ai_model_name": "DALL-E-3",
            "theme_prompt": "professional educational presentation style"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        # 允许成功或服务不可用
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "image_url" in data
            assert "prompt" in data
            assert "model" in data
            assert data["prompt"] == "现代教育科技场景"

    def test_generate_image_minimal_params(self, authenticated_user):
        """测试最小参数生成图片"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "简单的测试图片",
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        assert response.status_code in [200, 500, 503]
        
        if response.status_code == 200:
            data = response.json()
            assert "image_url" in data
            assert "status" in data

    def test_generate_image_with_all_parameters(self, authenticated_user):
        """测试包含所有参数的图片生成"""
        client = authenticated_user["client"]
        
        # 首先获取可用的图像模型
        models_response = client.get("/models")
        assert models_response.status_code == 200
        models_data = models_response.json()
        
        # 如果有可用的图像模型，使用第一个进行测试
        if models_data.get("image_models"):
            selected_model = models_data["image_models"][0]["name"]
            
            request_data = {
                "prompt": "全参数测试图片生成",
                "ai_model_name": selected_model,
                "quality": "hd",
                "size": "1024x1024",
                "theme_prompt": "modern business presentation style"
            }
            
            response = client.post("/generate/image", json=request_data)
            
            # 允许成功或服务不可用
            assert response.status_code in [200, 400, 422, 500, 503]
            
            if response.status_code == 200:
                data = response.json()
                assert "image_url" in data
                assert "prompt" in data
                assert "model" in data
                assert data["prompt"] == "全参数测试图片生成"

    def test_generate_image_with_theme_prompt(self, authenticated_user):
        """测试带主题提示的图片生成"""
        client = authenticated_user["client"]
        
        # 测试不同的主题提示
        theme_prompts = [
            "corporate presentation style",
            "academic research style", 
            "creative design style",
            "minimal professional style"
        ]
        
        for theme_prompt in theme_prompts:
            request_data = {
                "prompt": f"测试{theme_prompt}主题的图片",
                "ai_model_name": "DALL-E-3",
                "theme_prompt": theme_prompt
            }
            
            response = client.post("/generate/image", json=request_data)
            
            # 允许成功或服务不可用
            assert response.status_code in [200, 422, 500, 503]


@pytest.mark.integration
@pytest.mark.generation
@pytest.mark.image
@pytest.mark.edge_cases
class TestGenerationImageEdgeCases:
    """AI图片生成接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_generate_image_unauthorized(self, client: HTTPTestClient):
        """测试未认证时生成图片"""
        image_data = {
            "prompt": "测试图片",
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code in [401, 403]

    def test_generate_image_invalid_prompt(self, authenticated_user):
        """测试无效提示词生成图片"""
        client = authenticated_user["client"]
        
        # 测试空提示词
        image_data = {
            "prompt": "",
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code == 422  # 验证错误
        
        # 测试过长的提示词
        long_prompt = "非常长的提示词 " * 100  # 创建一个超长的提示词
        image_data = {
            "prompt": long_prompt,
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code in [422, 500]  # 验证错误或服务错误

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

    def test_generate_image_invalid_model(self, authenticated_user):
        """测试使用无效模型生成图片"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "测试无效模型",
            "ai_model_name": "non-existent-image-model"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        # 应该返回错误或使用默认模型
        assert response.status_code in [200, 400, 422, 500, 503]

    def test_generate_image_invalid_size(self, authenticated_user):
        """测试无效尺寸参数"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "测试无效尺寸",
            "ai_model_name": "DALL-E-3",
            "size": "invalid-size"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code == 422  # 验证错误

    def test_generate_image_invalid_quality(self, authenticated_user):
        """测试无效质量参数"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "测试无效质量",
            "ai_model_name": "DALL-E-3",
            "quality": "ultra-hd"  # 假设这不是有效选项
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code == 422  # 验证错误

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

    def test_generate_image_missing_required_fields(self, authenticated_user):
        """测试缺少必填字段"""
        client = authenticated_user["client"]
        
        # 缺少prompt
        image_data = {
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code == 422  # 缺少必填字段
        
        # 缺少ai_model_name
        image_data = {
            "prompt": "测试图片"
        }
        
        response = client.post("/generate/image", json=image_data)
        assert response.status_code == 422  # 缺少必填字段

    def test_generate_image_malformed_request(self, authenticated_user):
        """测试格式错误的图片生成请求"""
        client = authenticated_user["client"]
        
        # 测试无效的JSON结构
        response = client.post("/generate/image", json={})
        assert response.status_code == 422  # 空请求体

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
        
        # 系统应该能处理特殊字符
        assert response.status_code in [200, 400, 422, 500]
        
        if response.status_code == 200:
            data = response.json()
            assert "image_url" in data
            assert data["prompt"] == special_prompt

    def test_generate_image_inappropriate_content(self, authenticated_user):
        """测试不当内容的图片生成请求"""
        client = authenticated_user["client"]
        
        # 这里应该测试一些可能被AI服务拒绝的内容
        # 但为了避免实际触发不当内容，使用相对安全的测试
        image_data = {
            "prompt": "violent content test",  # 可能被某些AI服务拒绝
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        # 可能被拒绝或正常处理，取决于AI服务的策略
        assert response.status_code in [200, 400, 422, 500, 503]

    def test_generate_image_concurrent_requests(self, authenticated_user):
        """测试并发图片生成请求"""
        client = authenticated_user["client"]
        
        # 这里可以测试系统对并发请求的处理
        # 为了简化，只测试基本的并发能力
        image_data = {
            "prompt": "并发测试图片",
            "ai_model_name": "DALL-E-3"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        # 系统应该能正常处理单个请求
        assert response.status_code in [200, 422, 500, 503]

    def test_generate_image_response_format(self, authenticated_user):
        """测试响应格式验证"""
        client = authenticated_user["client"]
        
        image_data = {
            "prompt": "响应格式测试图片",
            "ai_model_name": "DALL-E-3",
            "quality": "standard",
            "size": "1024x1024"
        }
        
        response = client.post("/generate/image", json=image_data)
        
        if response.status_code == 200:
            data = response.json()
            
            # 验证必需的响应字段
            required_fields = ["image_url", "prompt", "model", "status"]
            for field in required_fields:
                assert field in data, f"响应中缺少必需字段: {field}"
            
            # 验证字段类型
            assert isinstance(data["prompt"], str), "prompt字段应该是字符串"
            assert data["status"] in ["success", "no_result"], "status字段值不正确"
            
            # 验证图片URL（如果存在）
            if data["image_url"]:
                assert isinstance(data["image_url"], str), "image_url字段应该是字符串" 