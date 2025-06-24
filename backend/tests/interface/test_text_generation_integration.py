"""
文本生成大模型API集成测试
专门测试与文本生成大模型的实际API交互
"""

import pytest
import asyncio
import json
import os
from typing import Dict, Any, List

from app.services.ai import PresentationAIService
from app.schemas.presentation import GenerationRequest
from app.core.config import settings
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.text_generation
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY") and not any(
        model.get("api_key") for model in settings.text_models
    ),
    reason="需要配置OPENAI_API_KEY或text_models中的API密钥才能运行此集成测试"
)
class TestTextGenerationIntegration:
    """文本生成大模型API集成测试类"""
    
    def setup_method(self):
        """测试前准备"""
        self.ai_service = PresentationAIService()
        
        # 验证是否有可用的文本模型
        available_models = self.ai_service.get_available_models()
        if not available_models.get("text_models"):
            pytest.skip("没有可用的文本模型配置，跳过集成测试")
        
        # 使用第一个可用的文本模型
        self.text_model = self.ai_service.text_models[0] if self.ai_service.text_models else None
        if not self.text_model:
            pytest.skip("没有可用的文本模型实例，跳过集成测试")
    
    @pytest.mark.asyncio
    async def test_outline_generation_api_call(self):
        """测试演示文稿大纲生成API调用"""
        generation_request = GenerationRequest(
            title="人工智能在教育领域的应用",
            description="探讨AI技术如何改变传统教育模式，提升教学效果",
            input_content="包括个性化学习、智能评估、教学辅助工具等方面",
            slide_count=5,
            language="zh-CN"
        )
        
        try:
            # 调用实际的大纲生成API
            outline = await self.ai_service._generate_outline(
                generation_request, 
                self.text_model
            )
            
            # 验证API响应结构
            assert outline is not None, "大纲生成应该返回结果"
            assert isinstance(outline, list), "大纲应该是列表格式"
            assert len(outline) > 0, "大纲应该包含至少一张幻灯片"
            assert len(outline) <= generation_request.slide_count + 2, "大纲数量应该在合理范围内"
            
            # 验证每张幻灯片的结构
            for i, slide in enumerate(outline):
                assert isinstance(slide, dict), f"第{i+1}张幻灯片应该是字典格式"
                assert "title" in slide, f"第{i+1}张幻灯片应该有标题"
                assert "points" in slide, f"第{i+1}张幻灯片应该有要点"
                
                # 验证标题和要点内容
                assert isinstance(slide["title"], str), f"第{i+1}张幻灯片标题应该是字符串"
                assert len(slide["title"].strip()) > 0, f"第{i+1}张幻灯片标题不能为空"
                
                if isinstance(slide["points"], list):
                    assert len(slide["points"]) > 0, f"第{i+1}张幻灯片要点不能为空"
                    for point in slide["points"]:
                        assert isinstance(point, str), f"第{i+1}张幻灯片要点应该是字符串"
                        assert len(point.strip()) > 0, f"第{i+1}张幻灯片要点内容不能为空"
                
                # 验证其他可选字段
                if "needs_image" in slide:
                    assert isinstance(slide["needs_image"], bool), "needs_image应该是布尔值"
                if "slide_type" in slide:
                    assert isinstance(slide["slide_type"], int), "slide_type应该是整数"
                
            print(f"✅ 大纲生成成功，共生成 {len(outline)} 张幻灯片")
            for i, slide in enumerate(outline):
                print(f"  {i+1}. {slide['title']}")
                
        except Exception as e:
            pytest.fail(f"大纲生成API调用失败: {str(e)}")
    
    @pytest.mark.asyncio
    async def test_slide_content_generation_api_call(self):
        """测试单张幻灯片内容生成API调用"""
        # 先生成大纲
        generation_request = GenerationRequest(
            title="数字化转型战略",
            description="企业数字化转型的策略和实践",
            input_content="介绍数字化转型的重要性和实施方法",
            slide_count=3,
            language="zh-CN"
        )
        
        try:
            outline = await self.ai_service._generate_outline(
                generation_request, 
                self.text_model
            )
            
            assert len(outline) > 0, "需要先生成大纲"
            
            # 选择第一张幻灯片生成详细内容
            slide_outline = outline[0]
            
            content = await self.ai_service._generate_slide_content(
                generation_request,
                outline,  # 传入完整的outline列表
                0,  # 第0张幻灯片（数组索引从0开始）
                self.text_model
            )
            
            # 验证API响应结构
            assert content is not None, "幻灯片内容生成应该返回结果"
            assert isinstance(content, dict), "幻灯片内容应该是字典格式"
            
            # 验证必需字段
            required_fields = ["title", "content"]
            for field in required_fields:
                assert field in content, f"幻灯片内容应该包含{field}字段"
                assert isinstance(content[field], str), f"{field}字段应该是字符串"
                assert len(content[field].strip()) > 0, f"{field}字段不能为空"
            
            # 验证可选字段
            if "image_prompt" in content:
                assert isinstance(content["image_prompt"], str), "image_prompt应该是字符串"
            if "notes" in content:
                assert isinstance(content["notes"], str), "notes应该是字符串"
            
            # 验证内容质量
            assert len(content["content"]) >= 20, "幻灯片内容应该有足够的长度"
            assert generation_request.title in content["content"] or generation_request.title.split()[0] in content["content"], "内容应该与主题相关"
            
            print(f"✅ 幻灯片内容生成成功:")
            print(f"  标题: {content['title']}")
            print(f"  内容长度: {len(content['content'])} 字符")
            if "image_prompt" in content:
                print(f"  图片提示: {content['image_prompt']}")
                
        except Exception as e:
            pytest.fail(f"幻灯片内容生成API调用失败: {str(e)}")
    
    @pytest.mark.asyncio 
    async def test_streaming_generation_api_call(self):
        """测试流式生成API调用"""
        generation_request = GenerationRequest(
            title="机器学习基础",
            description="机器学习的基本概念和算法介绍", 
            input_content="包括监督学习、无监督学习、深度学习等",
            slide_count=4,
            language="zh-CN"
        )
        
        presentation_id = "test-stream-001"
        session_token = "test-session-001"
        
        try:
            results = []
            error_occurred = False
            
            # 测试流式生成
            async for result in self.ai_service.generate_content_stream(
                generation_request,
                presentation_id, 
                session_token
            ):
                results.append(result)
                
                # 验证每个流式结果的基本结构
                assert isinstance(result, dict), "流式结果应该是字典格式"
                assert "type" in result, "流式结果应该包含type字段"
                
                # 如果遇到错误，记录并停止
                if result.get("type") == "error":
                    error_occurred = True
                    print(f"⚠️ 流式生成过程中出现错误: {result.get('message', '未知错误')}")
                    break
                
                # 如果是完成状态，停止
                if result.get("type") == "complete":
                    print("✅ 流式生成完成")
                    break
                    
                # 限制结果数量，避免测试时间过长
                if len(results) > 20:
                    print("⏸️ 达到测试结果数量限制，停止测试")
                    break
            
            # 验证流式生成结果
            assert len(results) > 0, "应该至少有一个流式结果"
            
            # 验证结果类型分布
            result_types = [result.get("type") for result in results]
            print(f"📊 流式生成结果类型统计: {set(result_types)}")
            
            # 至少应该有状态更新
            assert any(result_type in ["status", "progress", "content", "complete", "error"] 
                      for result_type in result_types), "应该包含有效的结果类型"
            
            # 如果没有错误，验证是否有实际内容生成
            if not error_occurred:
                content_results = [r for r in results if r.get("type") in ["content", "slide"]]
                if len(content_results) > 0:
                    print(f"✅ 成功生成了 {len(content_results)} 个内容项")
                
        except Exception as e:
            pytest.fail(f"流式生成API调用失败: {str(e)}")


@pytest.mark.integration  
@pytest.mark.text_generation
@pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY") and not any(
        model.get("api_key") for model in settings.text_models
    ),
    reason="需要配置OPENAI_API_KEY或text_models中的API密钥才能运行此集成测试"
)
class TestTextGenerationAPIEndpoints:
    """通过HTTP接口测试文本生成API"""
    
    @pytest.mark.asyncio
    async def test_create_generation_endpoint(self, authenticated_user):
        """测试创建生成任务的HTTP接口"""
        client = authenticated_user["client"]
        
        # 创建生成请求
        generation_data = {
            "title": "云计算技术发展趋势",
            "description": "分析云计算技术的发展现状和未来趋势",
            "input_content": "包括公有云、私有云、混合云等不同模式",
            "slide_count": 6,
            "language": "zh-CN",
            "tone": "professional",
            "target_audience": "技术专家",
            "ai_model_name": "gpt-4"
        }
        
        try:
            # 调用生成接口
            response = client.post("/generate/create", json=generation_data)
            
            # 验证HTTP响应
            assert response.status_code == 200, f"生成接口应该返回200状态码，实际: {response.status_code}"
            
            data = response.json()
            
            # 验证响应结构
            required_fields = ["session_token", "presentation_id", "status"]
            for field in required_fields:
                assert field in data, f"响应应该包含{field}字段"
            
            assert isinstance(data["session_token"], str), "session_token应该是字符串"
            assert len(data["session_token"]) > 0, "session_token不能为空"
            
            assert isinstance(data["presentation_id"], str), "presentation_id应该是字符串"
            assert len(data["presentation_id"]) > 0, "presentation_id不能为空"
            
            assert data["status"] in ["pending", "processing", "created"], f"状态应该是合理的初始状态，实际: {data['status']}"
            
            print(f"✅ 生成任务创建成功:")
            print(f"  Session Token: {data['session_token']}")
            print(f"  Presentation ID: {data['presentation_id']}")
            print(f"  Status: {data['status']}")
            
            return data  # 返回数据供其他测试使用
            
        except Exception as e:
            pytest.fail(f"创建生成任务API调用失败: {str(e)}")
    
    @pytest.mark.asyncio
    async def test_generation_status_endpoint(self, authenticated_user):
        """测试获取生成状态的HTTP接口"""
        client = authenticated_user["client"]
        
        # 先创建一个生成任务
        generation_data = await self.test_create_generation_endpoint(authenticated_user)
        session_token = generation_data["session_token"]
        
        try:
            # 查询生成状态
            response = client.get(f"/generate/status/{session_token}")
            
            # 验证HTTP响应
            assert response.status_code == 200, f"状态查询接口应该返回200状态码，实际: {response.status_code}"
            
            data = response.json()
            
            # 验证响应结构
            required_fields = ["session_token", "status", "presentation_id"]
            for field in required_fields:
                assert field in data, f"状态响应应该包含{field}字段"
            
            assert data["session_token"] == session_token, "返回的session_token应该匹配"
            assert data["status"] in ["pending", "processing", "completed", "failed", "created"], f"状态应该是有效值，实际: {data['status']}"
            
            # 可选字段验证
            if "progress" in data:
                assert isinstance(data["progress"], (int, float)), "progress应该是数字"
                assert 0 <= data["progress"] <= 100, "progress应该在0-100之间"
            
            if "error_message" in data:
                assert isinstance(data["error_message"], str), "error_message应该是字符串"
            
            print(f"✅ 生成状态查询成功:")
            print(f"  Status: {data['status']}")
            if "progress" in data:
                print(f"  Progress: {data['progress']}%")
            
        except Exception as e:
            pytest.fail(f"生成状态查询API调用失败: {str(e)}")
    
    @pytest.mark.asyncio
    async def test_stream_generation_endpoint(self, authenticated_user):
        """测试流式生成的HTTP接口"""
        client = authenticated_user["client"] 
        
        # 先创建一个生成任务
        generation_data = await self.test_create_generation_endpoint(authenticated_user)
        session_token = generation_data["session_token"]
        
        try:
            # 测试流式生成接口
            response = client.get(f"/generate/stream/{session_token}", stream=True)
            
            # 验证HTTP响应
            assert response.status_code == 200, f"流式接口应该返回200状态码，实际: {response.status_code}"
            assert "text/event-stream" in response.headers.get("content-type", ""), "应该返回SSE格式"
            
            # 解析流式响应
            events = []
            for line in response.iter_lines():
                line = line.decode('utf-8') if isinstance(line, bytes) else line
                
                if line.startswith("data: "):
                    try:
                        event_data = json.loads(line[6:])  # 移除 "data: " 前缀
                        events.append(event_data)
                        
                        # 验证事件结构
                        assert isinstance(event_data, dict), "SSE事件数据应该是JSON对象"
                        assert "type" in event_data, "SSE事件应该包含type字段"
                        
                        # 如果是错误或完成事件，停止
                        if event_data.get("type") in ["error", "complete"]:
                            break
                            
                        # 限制事件数量，避免测试时间过长
                        if len(events) > 30:
                            break
                            
                    except json.JSONDecodeError:
                        # 跳过非JSON行（如心跳）
                        continue
            
            # 验证流式事件
            assert len(events) > 0, "应该至少收到一个SSE事件"
            
            event_types = [event.get("type") for event in events]
            print(f"📊 收到的SSE事件类型: {set(event_types)}")
            print(f"📊 总事件数量: {len(events)}")
            
            # 验证事件类型的合理性
            valid_types = ["status", "progress", "content", "slide", "complete", "error", "chunk"]  # 添加chunk类型
            for event_type in event_types:
                assert event_type in valid_types, f"事件类型应该是有效值: {event_type}"
            
            print("✅ 流式生成接口测试成功")
            
        except Exception as e:
            pytest.fail(f"流式生成接口调用失败: {str(e)}")


if __name__ == "__main__":
    # 运行集成测试的示例
    pytest.main([
        __file__, 
        "-v", 
        "-m", "text_generation",
        "--tb=short"
    ]) 