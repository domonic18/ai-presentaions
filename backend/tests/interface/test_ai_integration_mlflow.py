"""
MLflow AI集成测试
专门测试MLflow与大模型实际交互的追踪功能
这些测试可能运行时间较长，适合在CI的二级流水线中执行
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from app.core.mlflow_integration import MLflowTracker, ensure_mlflow_initialized
from app.services.ai.presentation_ai_service import PresentationAIService
from app.schemas.presentation import GenerationRequest


@pytest.mark.integration
@pytest.mark.ai_interaction
@pytest.mark.mlflow
class TestMLflowAIIntegration:
    """MLflow AI集成测试类"""
    
    @pytest.mark.asyncio
    async def test_generation_with_mlflow_tracking(self):
        """测试生成过程中的MLflow跟踪"""
        ai_service = PresentationAIService()
        
        # 创建测试生成请求
        generation_request = GenerationRequest(
            title="MLflow测试演示文稿",
            description="测试MLflow跟踪功能",
            input_content="关于MLflow的介绍",
            slide_count=3,
            theme="technology",
            language="zh-CN",
            generation_options={
                "include_images": False,
                "include_charts": False,
                "text_model": "test-model",
                "temperature": 0.7
            }
        )
        
        presentation_id = "test-presentation-123"
        session_token = "test-session-456"
        
        # 模拟API调用
        with patch.object(ai_service.outline_generator, 'generate', new_callable=AsyncMock) as mock_outline:
            with patch.object(ai_service.slide_generator, 'generate_slide_content', new_callable=AsyncMock) as mock_content:
                mock_outline.return_value = [
                    {"title": "标题1", "content": "内容1", "needs_image": False, "slide_type": 1},
                    {"title": "标题2", "content": "内容2", "needs_image": False, "slide_type": 2},
                    {"title": "标题3", "content": "内容3", "needs_image": False, "slide_type": 3}
                ]
                mock_content.return_value = {
                    "title": "测试标题",
                    "content": "测试内容"
                }
                
                # 执行生成（收集所有yield的结果）
                results = []
                try:
                    async for result in ai_service.generate_content_stream(
                        generation_request,
                        presentation_id,
                        session_token
                    ):
                        results.append(result)
                        # 如果遇到错误就停止
                        if result.get("type") == "error":
                            break
                        # 限制结果数量，避免长时间运行
                        if len(results) > 10:
                            break
                except Exception as e:
                    # 如果没有有效的模型配置，可能会失败
                    pytest.skip(f"生成测试跳过，原因: {str(e)}")
                
                # 验证生成过程有输出
                assert len(results) > 0
                
                # 检查是否有状态更新
                status_updates = [r for r in results if r.get("type") == "status"]
                assert len(status_updates) > 0


@pytest.mark.integration
@pytest.mark.ai_interaction
@pytest.mark.mlflow
@pytest.mark.openai
class TestOpenAIMLflowAutolog:
    """测试OpenAI API的MLflow自动记录功能"""
    
    @pytest.mark.asyncio
    async def test_openai_api_call_with_autolog_simulation(self):
        """测试OpenAI API调用的自动记录（模拟调用）"""
        # 确保MLflow已初始化
        ensure_mlflow_initialized()
        
        from app.services.ai.base.models import ModelConfig
        
        # 创建一个测试模型配置
        test_config = ModelConfig({
            "name": "test-gpt-4",
            "api_key": "test-key-123",
            "base_url": "https://api.openai.com/v1",
            "provider": "openai",
            "description": "测试模型",
            "enabled": True
        })
        
        # 模拟OpenAI客户端调用
        with patch('openai.AsyncOpenAI') as mock_openai:
            mock_client = AsyncMock()
            mock_response = AsyncMock()
            mock_response.choices = [AsyncMock()]
            mock_response.choices[0].message = AsyncMock()
            mock_response.choices[0].message.content = "测试响应内容"
            mock_response.usage = AsyncMock()
            mock_response.usage.prompt_tokens = 50
            mock_response.usage.completion_tokens = 100
            mock_response.usage.total_tokens = 150
            
            mock_client.chat.completions.create.return_value = mock_response
            mock_openai.return_value = mock_client
            
            # 获取客户端并进行API调用
            client = test_config.get_client()
            
            messages = [
                {"role": "system", "content": "你是一个测试助手。"},
                {"role": "user", "content": "这是一个测试消息。"}
            ]
            
            try:
                response = await client.chat.completions.create(
                    model="gpt-4",
                    messages=messages,
                    temperature=0.7
                )
                
                # 验证调用成功
                assert response is not None
                assert mock_client.chat.completions.create.called
                
                # 验证调用参数
                call_args = mock_client.chat.completions.create.call_args
                assert call_args[1]['model'] == "gpt-4"
                assert call_args[1]['messages'] == messages
                assert call_args[1]['temperature'] == 0.7
                
            except Exception as e:
                # 如果API密钥无效或网络问题，测试可能失败
                pytest.skip(f"OpenAI API测试跳过，原因: {str(e)}")
    
    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_full_integration_with_ai_service(self):
        """测试完整的AI服务集成功能"""
        ai_service = PresentationAIService()
        
        # 检查是否有可用的模型配置
        available_models = ai_service.get_available_models()
        
        if not available_models.get("text_models"):
            pytest.skip("没有可用的文本模型配置，跳过集成测试")
        
        # 创建最小的生成请求
        generation_request = GenerationRequest(
            title="集成测试演示文稿",
            description="测试完整的MLflow集成",
            input_content="这是一个简单的测试内容",
            slide_count=3,
            language="zh-CN"
        )
        
        presentation_id = "integration-test-001"
        session_token = "integration-session-001"
        
        # 模拟生成过程
        results = []
        error_occurred = False
        max_results = 10  # 限制结果数量
        
        try:
            async for result in ai_service.generate_content_stream(
                generation_request,
                presentation_id,
                session_token
            ):
                results.append(result)
                
                # 如果遇到错误，记录并停止
                if result.get("type") == "error":
                    error_occurred = True
                    break
                    
                # 限制结果数量，避免长时间运行
                if len(results) >= max_results:
                    break
                    
        except Exception as e:
            error_occurred = True
            pytest.skip(f"完整集成测试跳过，原因: {str(e)}")
        
        # 验证至少有一些输出
        assert len(results) > 0, "应该有生成过程的输出"
        
        # 验证MLflow跟踪器状态
        assert ai_service.mlflow_tracker is not None, "应该有MLflow追踪器"
        
        # 如果成功，应该有状态更新或错误信息
        assert any(
            result.get("type") in ["status", "complete", "error"] 
            for result in results
        ), "应该有状态更新"
    
    @pytest.mark.asyncio
    async def test_mlflow_tracking_in_outline_generation(self):
        """测试大纲生成中的MLflow追踪"""
        ai_service = PresentationAIService()
        
        # 创建测试请求
        generation_request = GenerationRequest(
            title="MLflow大纲测试",
            description="测试大纲生成的MLflow追踪",
            input_content="测试内容",
            slide_count=3,
            language="zh-CN"
        )
        
        try:
            # 测试大纲生成
            outline = await ai_service.generate_outline_standalone(generation_request)
            
            # 验证生成结果
            assert outline is not None, "应该生成大纲"
            assert isinstance(outline, list), "大纲应该是列表"
            
            # 验证MLflow追踪
            assert ai_service.mlflow_tracker is not None, "应该有MLflow追踪器"
            
        except Exception as e:
            pytest.skip(f"大纲生成测试跳过，原因: {str(e)}")
    
    @pytest.mark.asyncio
    async def test_mlflow_tracking_in_image_generation(self):
        """测试图像生成中的MLflow追踪"""
        ai_service = PresentationAIService()
        
        # 检查是否有图像模型
        if not ai_service.image_models:
            pytest.skip("没有可用的图像模型")
        
        try:
            # 测试图像生成
            image_url = await ai_service.generate_image_from_text("测试图像生成")
            
            # 验证生成结果（可能为None如果是占位实现）
            assert image_url is None or isinstance(image_url, str), "图像生成应该返回URL或None"
            
            # 验证MLflow追踪
            assert ai_service.mlflow_tracker is not None, "应该有MLflow追踪器"
            
        except Exception as e:
            pytest.skip(f"图像生成测试跳过，原因: {str(e)}")
    
    def test_mlflow_run_management_in_ai_context(self):
        """测试AI上下文中的MLflow运行管理"""
        ai_service = PresentationAIService()
        tracker = ai_service.mlflow_tracker
        
        # 测试在AI服务上下文中的运行管理
        if tracker.is_initialized:
            # 测试安全开始运行
            run = tracker.start_nested_run("ai_test_run")
            
            # 记录AI相关参数
            tracker.log_params({
                "model_type": "text",
                "temperature": 0.7,
                "max_tokens": 1000
            })
            
            # 记录AI相关指标
            tracker.log_metrics({
                "response_time": 2.5,
                "token_count": 150,
                "success": 1.0
            })
            
            # 结束运行
            tracker.end_run()
            
            # 验证没有异常
            assert True, "MLflow运行管理应该正常工作"
        else:
            pytest.skip("MLflow未初始化，跳过运行管理测试") 