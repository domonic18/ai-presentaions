"""
图像生成功能单元测试
测试图像生成相关的配置、模型管理、提示词处理等纯逻辑功能
不包含实际的API调用，确保测试快速稳定
"""

import pytest
from typing import Dict, Any, List

from app.services.presentation.generator_service import PresentationGeneratorService
from app.services.common.models import ModelConfig
from app.schemas.presentation import PresentationGenerationRequest
from app.prompts import get_prompt_manager

# 兼容旧命名
PresentationAIService = PresentationGeneratorService


@pytest.mark.unit
@pytest.mark.image_generation
class TestImageGenerationConfig:
    """图像生成配置测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
        self.prompt_manager = get_prompt_manager()
        
        # 注入最小图像模型，避免依赖外部配置或数据库
        if not self.ai_service.image_models:
            self.ai_service.image_models = [ModelConfig({
                "name": "dall-e-3",
                "api_key": "test-key",
                "base_url": "https://api.test.com/v1",
                "provider": "openai",
                "enabled": True,
                "quality": "hd",
                "size": "1024x1024"
            })]
            self.ai_service.default_image_model = self.ai_service.image_models[0]
        
        # 模拟图像生成请求
        self.sample_generation_request = PresentationGenerationRequest(
            title="测试演示文稿",
            outline=["第一部分", "第二部分", "第三部分"],
            slide_count=5,
            language="zh-CN"
        )
    
    def test_model_config_loading(self):
        """测试模型配置加载（纯逻辑）"""
        assert len(self.ai_service.image_models) > 0, "应该有可用的图像模型"
        default_image_model = self.ai_service.default_image_model
        assert default_image_model is not None, "应该有默认图像模型"
        assert isinstance(default_image_model, ModelConfig), "默认模型应该是ModelConfig实例"
        # 仅校验字段存在，不校验真实密钥
        assert hasattr(default_image_model, 'name')
        assert hasattr(default_image_model, 'api_key')
        assert hasattr(default_image_model, 'base_url')
        assert hasattr(default_image_model, 'provider')
    
    def test_image_model_by_name(self):
        """测试通过名称获取图像模型"""
        model_name = self.ai_service.image_models[0].name
        retrieved_model = self.ai_service.get_image_model_by_name(model_name)
        assert retrieved_model is not None
        assert retrieved_model.name == model_name
        assert self.ai_service.get_image_model_by_name("non-existent-model") is None
    
    def test_image_prompt_template_loading(self):
        """测试图像提示词模板加载"""
        template = self.prompt_manager.get_template("image", "image_generation")
        assert template is not None
        assert "system_prompt" in template
        assert "user_prompt" in template
        assert "temperature" in template
        assert "max_tokens" in template
    
    def test_image_prompt_rendering(self):
        """测试图像提示词渲染"""
        user_prompt = self.prompt_manager.render_user_prompt(
            "image", "image_generation",
            image_prompt="一个现代化的办公室场景",
            theme_prompt="professional business presentation"
        )
        assert user_prompt is not None
        assert "现代化的办公室场景" in user_prompt
        assert "professional business presentation" in user_prompt
        system_prompt = self.prompt_manager.render_system_prompt("image", "image_generation")
        assert system_prompt is not None and len(system_prompt) > 0
    
    def test_image_prompt_optimization(self):
        """测试图像提示词优化"""
        cases = [
            {"input": "办公室", "theme": "business", "expected": ["办公室", "business"]},
            {"input": "数据分析图表", "theme": "professional", "expected": ["数据分析", "professional"]},
            {"input": "团队协作", "theme": "modern", "expected": ["团队协作", "modern"]},
        ]
        for c in cases:
            optimized = self.prompt_manager.render_user_prompt(
                "image", "image_generation", image_prompt=c["input"], theme_prompt=c["theme"]
            )
            assert optimized is not None
            for kw in c["expected"]:
                assert kw in optimized
    
    def test_image_generation_config_validation(self):
        """测试图像生成配置验证（纯字段校验与客户端可实例化）"""
        for model in self.ai_service.image_models:
            assert model.name
            assert isinstance(model.api_key, str)
            assert model.base_url
            assert model.provider
            # 仅验证能构造客户端对象，不做真实请求
            client = model.get_client()
            assert client is not None


@pytest.mark.unit
@pytest.mark.image_generation
class TestImageGenerationLogic:
    """图像生成逻辑测试"""
    
    def setup_method(self):
        self.ai_service = PresentationAIService()
        if not self.ai_service.image_models:
            self.ai_service.image_models = [ModelConfig({
                "name": "dall-e-3",
                "api_key": "test-key",
                "base_url": "https://api.test.com/v1",
                "provider": "openai",
                "enabled": True,
                "quality": "hd",
                "size": "1024x1024"
            })]
            self.ai_service.default_image_model = self.ai_service.image_models[0]
    
    def test_image_generation_configuration(self):
        models_config = self.ai_service.get_available_models()
        assert "image_models" in models_config
        assert "defaults" in models_config
        defaults = models_config.get("defaults", {})
        if defaults:
            # 只要存在可用模型即可
            assert isinstance(models_config["image_models"], list)
    
    def test_image_generator_initialization(self):
        assert hasattr(self.ai_service, 'image_generator')
        assert self.ai_service.image_generator is not None
        assert hasattr(self.ai_service, 'generate_image_from_text')
    
    def test_generate_image_from_text_interface(self):
        import inspect
        sig = inspect.signature(self.ai_service.generate_image_from_text)
        param_names = list(sig.parameters.keys())
        assert 'text_prompt' in param_names
        assert 'ai_model_name' in param_names 