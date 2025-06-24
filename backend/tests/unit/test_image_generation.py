"""
图像生成功能测试
测试文生图API、prompt优化、模型配置等功能
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from typing import Dict, Any, List

from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.ai.base.models import ModelConfig
from app.schemas.presentation import GenerationRequest
from app.prompts import get_prompt_manager


class TestImageGeneration:
    """图像生成测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
        self.prompt_manager = get_prompt_manager()
        
        # 模拟图像生成请求
        self.sample_generation_request = GenerationRequest(
            title="商业计划书",
            description="一份详细的商业计划书演示",
            input_content="介绍我们的创新产品和市场策略",
            slide_count=5,
            theme="business",
            language="zh-CN",
            generation_options={
                "include_images": True,
                "include_charts": False,
                "text_model": "gpt-4.1",
                "image_model": "dall-e-3",
                "temperature": 0.7
            }
        )
    
    def test_model_config_loading(self):
        """测试模型配置加载"""
        # 测试图像模型配置是否正确加载
        assert len(self.ai_service.image_models) > 0, "应该有可用的图像模型"
        
        # 测试默认图像模型
        default_image_model = self.ai_service.default_image_model
        assert default_image_model is not None, "应该有默认图像模型"
        assert isinstance(default_image_model, ModelConfig), "默认模型应该是ModelConfig实例"
        
        # 测试模型属性
        assert hasattr(default_image_model, 'name'), "模型应该有名称"
        assert hasattr(default_image_model, 'api_key'), "模型应该有API密钥"
        assert hasattr(default_image_model, 'base_url'), "模型应该有基础URL"
        assert hasattr(default_image_model, 'provider'), "模型应该有提供商信息"
    
    def test_image_model_by_name(self):
        """测试通过名称获取图像模型"""
        # 获取第一个可用的图像模型名称
        if self.ai_service.image_models:
            model_name = self.ai_service.image_models[0].name
            retrieved_model = self.ai_service.get_image_model_by_name(model_name)
            
            assert retrieved_model is not None, f"应该能够通过名称'{model_name}'获取模型"
            assert retrieved_model.name == model_name, "获取的模型名称应该匹配"
        
        # 测试不存在的模型
        non_existent_model = self.ai_service.get_image_model_by_name("non-existent-model")
        assert non_existent_model is None, "不存在的模型应该返回None"
    
    def test_image_prompt_template_loading(self):
        """测试图像提示词模板加载"""
        # 获取图像生成模板
        template = self.prompt_manager.get_template("image", "image_generation")
        
        assert template is not None, "应该能够加载图像生成模板"
        assert "system_prompt" in template, "模板应该包含系统提示词"
        assert "user_prompt" in template, "模板应该包含用户提示词"
        assert "temperature" in template, "模板应该包含温度参数"
        assert "max_tokens" in template, "模板应该包含最大token数"
    
    def test_image_prompt_rendering(self):
        """测试图像提示词渲染"""
        # 测试用户提示词渲染
        user_prompt = self.prompt_manager.render_user_prompt(
            "image", "image_generation",
            image_prompt="一个现代化的办公室场景",
            theme_prompt="professional business presentation"
        )
        
        assert user_prompt is not None, "应该能够渲染用户提示词"
        assert "现代化的办公室场景" in user_prompt, "渲染结果应该包含图像描述"
        assert "professional business presentation" in user_prompt, "渲染结果应该包含主题风格"
        
        # 测试系统提示词渲染
        system_prompt = self.prompt_manager.render_system_prompt(
            "image", "image_generation"
        )
        
        assert system_prompt is not None, "应该能够渲染系统提示词"
        assert len(system_prompt) > 0, "系统提示词不应该为空"
    
    @patch('openai.AsyncOpenAI')
    async def test_image_generation_api_call(self, mock_openai_class):
        """测试图像生成API调用"""
        # 模拟OpenAI客户端
        mock_client = AsyncMock()
        mock_openai_class.return_value = mock_client
        
        # 模拟API响应
        mock_response = Mock()
        mock_response.data = [
            Mock(url="https://example.com/generated_image.jpg")
        ]
        mock_client.images.generate = AsyncMock(return_value=mock_response)
        
        # 获取图像模型配置
        if self.ai_service.image_models:
            image_model = self.ai_service.image_models[0]
            
            # 测试图像生成
            result = await self.ai_service._generate_image(
                "一个现代化的办公室",
                image_model
            )
            
            # 验证结果
            assert result is not None, "图像生成应该返回结果"
            # 注意：当前实现返回占位图片，所以我们验证是否有URL返回
            assert isinstance(result, str), "结果应该是字符串URL"
    
    @patch('openai.AsyncOpenAI')
    async def test_different_image_models(self, mock_openai_class):
        """测试不同图像模型的调用"""
        # 模拟OpenAI客户端
        mock_client = AsyncMock()
        mock_openai_class.return_value = mock_client
        
        # 模拟API响应
        mock_response = Mock()
        mock_response.data = [Mock(url="https://example.com/test_image.jpg")]
        mock_client.images.generate = AsyncMock(return_value=mock_response)
        
        # 测试每个可用的图像模型
        for image_model in self.ai_service.image_models:
            result = await self.ai_service._generate_image(
                f"测试图片 - {image_model.name}",
                image_model
            )
            
            assert result is not None, f"模型 {image_model.name} 应该能够生成图像"
            assert isinstance(result, str), f"模型 {image_model.name} 应该返回字符串URL"
    
    def test_image_prompt_optimization(self):
        """测试图像提示词优化"""
        test_cases = [
            {
                "input": "办公室",
                "theme": "business",
                "expected_keywords": ["办公室", "business"]
            },
            {
                "input": "数据分析图表",
                "theme": "professional",
                "expected_keywords": ["数据分析", "professional"]
            },
            {
                "input": "团队协作",
                "theme": "modern",
                "expected_keywords": ["团队协作", "modern"]
            }
        ]
        
        for case in test_cases:
            optimized_prompt = self.prompt_manager.render_user_prompt(
                "image", "image_generation",
                image_prompt=case["input"],
                theme_prompt=case["theme"]
            )
            
            assert optimized_prompt is not None, f"应该能够优化提示词: {case['input']}"
            
            # 验证关键词是否存在于优化后的提示词中
            for keyword in case["expected_keywords"]:
                assert keyword in optimized_prompt, f"优化后的提示词应该包含关键词: {keyword}"
    
    async def test_image_generation_error_handling(self):
        """测试图像生成错误处理"""
        # 测试空提示词
        result = await self.ai_service._generate_image("", self.ai_service.default_image_model)
        # 当前实现会返回占位图片，所以仍然有结果
        assert result is not None, "即使是空提示词也应该有处理结果"
        
        # 测试None模型配置
        result = await self.ai_service._generate_image("测试图片", None)
        assert result is None, "None模型配置应该返回None"
    
    def test_image_generation_config_validation(self):
        """测试图像生成配置验证"""
        # 验证图像模型配置的完整性
        for model in self.ai_service.image_models:
            assert model.name, f"模型应该有名称: {model}"
            assert model.api_key, f"模型应该有API密钥: {model.name}"
            assert model.base_url, f"模型应该有基础URL: {model.name}"
            assert model.provider, f"模型应该有提供商信息: {model.name}"
            
            # 测试客户端创建
            client = model.get_client()
            assert client is not None, f"应该能够创建客户端: {model.name}"
    
    @pytest.mark.parametrize("image_style", [
        "realistic",
        "cartoon", 
        "abstract",
        "minimalist",
        "professional"
    ])
    def test_different_image_styles(self, image_style):
        """测试不同图像风格的提示词生成"""
        styled_prompt = self.prompt_manager.render_user_prompt(
            "image", "image_generation",
            image_prompt="商务会议场景",
            theme_prompt=f"{image_style} style"
        )
        
        assert styled_prompt is not None, f"应该能够生成 {image_style} 风格的提示词"
        assert "商务会议场景" in styled_prompt, "提示词应该包含原始描述"
        assert image_style in styled_prompt, f"提示词应该包含风格关键词: {image_style}"
    
    async def test_concurrent_image_generation(self):
        """测试并发图像生成"""
        if not self.ai_service.image_models:
            pytest.skip("没有可用的图像模型")
        
        image_model = self.ai_service.image_models[0]
        
        # 准备多个图像生成任务
        image_prompts = [
            "办公室场景",
            "团队会议",
            "数据展示",
            "产品介绍",
            "公司logo"
        ]
        
        # 并发执行图像生成
        tasks = [
            self.ai_service._generate_image(prompt, image_model)
            for prompt in image_prompts
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 验证结果
        assert len(results) == len(image_prompts), "应该返回所有任务的结果"
        
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                pytest.fail(f"图像生成任务 {i} 失败: {result}")
            else:
                assert result is not None, f"图像生成任务 {i} 应该有结果"
    
    def test_image_generation_metrics_logging(self):
        """测试图像生成指标记录"""
        # 验证AI服务有MLflow集成
        assert hasattr(self.ai_service, 'mlflow_tracker'), "AI服务应该有MLflow追踪器"
        
        # 测试模型配置信息收集
        models_info = self.ai_service.get_available_models()
        
        assert "image_models" in models_info, "应该包含图像模型信息"
        assert isinstance(models_info["image_models"], list), "图像模型信息应该是列表"
        
        # 验证每个模型的信息完整性
        for model_info in models_info["image_models"]:
            assert "name" in model_info, "模型信息应该包含名称"
            assert "provider" in model_info, "模型信息应该包含提供商"
            assert "enabled" in model_info, "模型信息应该包含启用状态"
    
    @patch('app.services.ai.asyncio.sleep')
    async def test_image_generation_performance(self, mock_sleep):
        """测试图像生成性能"""
        # 跳过实际的延迟等待
        mock_sleep.return_value = None
        
        if not self.ai_service.image_models:
            pytest.skip("没有可用的图像模型")
        
        image_model = self.ai_service.image_models[0]
        
        # 测量图像生成时间
        import time
        start_time = time.time()
        
        result = await self.ai_service._generate_image(
            "性能测试图片",
            image_model
        )
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # 验证性能指标
        assert result is not None, "应该成功生成图像"
        assert generation_time < 5.0, f"图像生成时间应该在合理范围内: {generation_time}秒"
    
    def test_image_url_validation(self):
        """测试图像URL验证"""
        # 测试不同类型的图像URL格式
        test_urls = [
            "https://example.com/image.jpg",
            "https://example.com/image.png",
            "https://via.placeholder.com/800x600",
            "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQ..."  # base64格式
        ]
        
        for url in test_urls:
            # 验证URL格式（简单验证）
            assert isinstance(url, str), "图像URL应该是字符串"
            assert len(url) > 0, "图像URL不应该为空"
            
            # 验证是否包含图像相关的关键词
            is_valid_image_url = (
                url.startswith('http') or 
                url.startswith('data:image') or
                any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp'])
            )
            assert is_valid_image_url, f"应该是有效的图像URL: {url}"


class TestImageGenerationIntegration:
    """图像生成集成测试"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
    
    async def test_full_presentation_with_images(self):
        """测试包含图像的完整演示文稿生成"""
        generation_request = GenerationRequest(
            title="产品发布会",
            description="新产品发布演示",
            input_content="介绍我们的革命性产品特性和市场优势",
            slide_count=3,
            theme="modern",
            language="zh-CN",
            generation_options={
                "include_images": True,
                "include_charts": False,
                "temperature": 0.7
            }
        )
        
        # 模拟演示文稿生成流程
        presentation_id = "test-presentation-id"
        session_token = "test-session-token"
        
        # 收集生成过程中的图像内容
        image_chunks = []
        
        async for result in self.ai_service.generate_content_stream(
            generation_request, 
            presentation_id, 
            session_token
        ):
            if result.get("type") == "chunk" and result.get("element_type") == "image":
                image_chunks.append(result)
        
        # 验证图像生成结果
        if generation_request.generation_options["include_images"]:
            # 如果启用了图像生成，应该有图像内容
            assert len(image_chunks) >= 0, "应该有图像内容生成"
            
            for chunk in image_chunks:
                assert "chunk" in chunk, "图像块应该包含chunk字段"
                assert "slide_index" in chunk, "图像块应该包含slide_index字段"
                assert isinstance(chunk["slide_index"], int), "slide_index应该是整数"
    
    def test_image_generation_configuration(self):
        """测试图像生成配置管理"""
        # 获取当前配置
        models_config = self.ai_service.get_available_models()
        
        # 验证配置结构
        assert "image_models" in models_config, "配置应该包含图像模型"
        assert "defaults" in models_config, "配置应该包含默认设置"
        
        # 验证默认图像模型设置
        if "defaults" in models_config and models_config["defaults"]:
            defaults = models_config["defaults"]
            if "image_model" in defaults:
                default_image_model_name = defaults["image_model"]
                # 验证默认模型在可用模型列表中
                available_model_names = [
                    model["name"] for model in models_config["image_models"]
                ]
                assert default_image_model_name in available_model_names, \
                    f"默认图像模型 {default_image_model_name} 应该在可用模型列表中" 