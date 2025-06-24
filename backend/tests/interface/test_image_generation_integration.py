"""
图像生成大模型API集成测试
专门测试与图像生成大模型的实际API交互
"""

import pytest
import asyncio
import json
import os
import requests
from typing import Dict, Any, List
from unittest.mock import patch

from app.services.ai import PresentationAIService
from app.schemas.presentation import GenerationRequest
from app.core.config import settings
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.image_generation
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY") and not any(
        model.get("api_key") for model in settings.image_models
    ),
    reason="需要配置OPENAI_API_KEY或image_models中的API密钥才能运行此集成测试"
)
class TestImageGenerationIntegration:
    """图像生成大模型API集成测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
        
        # 验证是否有可用的图像模型
        available_models = self.ai_service.get_available_models()
        if not available_models.get("image_models"):
            pytest.skip("没有可用的图像模型配置，跳过集成测试")
        
        # 使用第一个可用的图像模型
        self.image_model = self.ai_service.image_models[0] if self.ai_service.image_models else None
        if not self.image_model:
            pytest.skip("没有可用的图像模型实例，跳过集成测试")
    
    @pytest.mark.asyncio
    async def test_single_image_generation_api_call(self):
        """测试单张图像生成API调用"""
        test_prompts = [
            "一个现代化的办公室环境，包含电脑和办公桌",
            "数据分析图表和图形界面的可视化展示",
            "团队协作会议室，有白板和投影仪"
        ]
        
        for i, prompt in enumerate(test_prompts):
            try:
                # 调用实际的图像生成API
                image_url = await self.ai_service._generate_image(
                    prompt,
                    self.image_model
                )
                
                # 验证API响应
                assert image_url is not None, f"图像生成应该返回结果: {prompt}"
                assert isinstance(image_url, str), f"图像URL应该是字符串: {prompt}"
                assert len(image_url) > 0, f"图像URL不能为空: {prompt}"
                
                print(f"✅ 图像生成成功 ({i+1}/{len(test_prompts)}): {prompt[:50]}...")
                print(f"   生成的图像URL: {image_url[:100]}{'...' if len(image_url) > 100 else ''}")
                
                # 添加短暂延迟，避免API限流
                await asyncio.sleep(1)
                
            except Exception as e:
                pytest.fail(f"图像生成API调用失败: {prompt} - {str(e)}")
    
    @pytest.mark.asyncio
    async def test_different_image_models(self):
        """测试不同图像模型的API调用"""
        test_prompt = "商业演示文稿中的专业图表和数据可视化"
        
        # 测试所有可用的图像模型
        for model in self.ai_service.image_models:
            try:
                image_url = await self.ai_service._generate_image(
                    test_prompt,
                    model
                )
                
                # 验证每个模型的响应
                assert image_url is not None, f"模型 {model.name} 应该能够生成图像"
                assert isinstance(image_url, str), f"模型 {model.name} 应该返回字符串URL"
                assert len(image_url) > 0, f"模型 {model.name} 返回的URL不能为空"
                
                print(f"✅ 模型 {model.name} 图像生成成功")
                print(f"   URL: {image_url[:80]}{'...' if len(image_url) > 80 else ''}")
                
                # 添加延迟
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"⚠️ 模型 {model.name} 图像生成失败: {str(e)}")
                # 如果是API密钥或配置问题，跳过而不是失败
                if "api_key" in str(e).lower() or "unauthorized" in str(e).lower():
                    pytest.skip(f"模型 {model.name} API配置问题，跳过测试")
                else:
                    pytest.fail(f"模型 {model.name} 图像生成失败: {str(e)}")


@pytest.mark.integration
@pytest.mark.image_generation  
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY") and not any(
        model.get("api_key") for model in settings.image_models
    ),
    reason="需要配置OPENAI_API_KEY或image_models中的API密钥才能运行此集成测试"
)
class TestImageGenerationAPIEndpoints:
    """通过HTTP接口测试图像生成API"""
    
    @pytest.mark.asyncio
    async def test_generate_presentation_with_images_endpoint(self, authenticated_user):
        """测试包含图像的演示文稿生成HTTP接口"""
        client = authenticated_user["client"]
        
        # 创建包含图像的生成请求
        generation_data = {
            "title": "产品发布会演示",
            "description": "新产品发布的完整演示文稿",
            "input_content": "包括产品介绍、功能特点、市场定位等内容",
            "slide_count": 4,
            "language": "zh-CN",
            "tone": "professional",
            "target_audience": "投资者",
            "ai_model_name": "gpt-4",
            "include_images": True  # 明确要求包含图像
        }
        
        try:
            # 调用生成接口
            response = client.post("/generate/create", json=generation_data)
            
            # 验证HTTP响应
            assert response.status_code == 200, f"生成接口应该返回200状态码，实际: {response.status_code}"
            
            data = response.json()
            
            # 验证响应结构
            assert "session_token" in data, "响应应该包含session_token"
            assert "presentation_id" in data, "响应应该包含presentation_id"
            
            session_token = data["session_token"]
            presentation_id = data["presentation_id"]
            
            print(f"✅ 包含图像的演示文稿生成任务创建成功:")
            print(f"   Session Token: {session_token}")
            print(f"   Presentation ID: {presentation_id}")
            
            # 等待一段时间让生成过程开始
            await asyncio.sleep(3)
            
            # 查询生成状态，验证图像生成流程
            status_response = client.get(f"/generate/status/{session_token}")
            assert status_response.status_code == 200, "状态查询应该成功"
            
            status_data = status_response.json()
            print(f"   当前状态: {status_data.get('status', 'unknown')}")
            
            # 如果有进度信息，显示
            if "progress" in status_data:
                print(f"   进度: {status_data['progress']}%")
            
            return {"session_token": session_token, "presentation_id": presentation_id}
            
        except Exception as e:
            pytest.fail(f"包含图像的演示文稿生成API调用失败: {str(e)}")


if __name__ == "__main__":
    # 运行集成测试的示例
    pytest.main([
        __file__, 
        "-v", 
        "-m", "image_generation",
        "--tb=short"
    ])
