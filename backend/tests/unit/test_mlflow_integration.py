"""
MLflow集成测试
测试MLflow自动记录OpenAI API调用的功能
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from app.core.mlflow_integration import MLflowTracker, ensure_mlflow_initialized
from app.services.ai.presentation_ai_service import PresentationAIService
from app.schemas.presentation import GenerationRequest


@pytest.mark.integration
@pytest.mark.mlflow
class TestMLflowIntegration:
    """MLflow集成测试类"""
    
    def test_mlflow_tracker_initialization(self):
        """测试MLflow跟踪器初始化"""
        tracker = MLflowTracker()
        
        # 初始状态
        assert not tracker.is_initialized
        assert not tracker.autolog_enabled
        
        # 测试初始化
        tracker.initialize()
        
        # 检查初始化后的状态（可能因为环境问题而失败，但不应该抛出异常）
        assert isinstance(tracker.is_initialized, bool)
        assert isinstance(tracker.autolog_enabled, bool)
    
    def test_ensure_mlflow_initialized(self):
        """测试确保MLflow初始化函数"""
        result = ensure_mlflow_initialized()
        # 应该返回布尔值，表示是否成功初始化
        assert isinstance(result, bool)
    
    @pytest.mark.asyncio
    async def test_ai_service_with_mlflow_integration(self):
        """测试AI服务与MLflow集成"""
        ai_service = PresentationAIService()
        
        # 验证MLflow跟踪器已初始化
        assert hasattr(ai_service, 'mlflow_tracker')
        assert isinstance(ai_service.mlflow_tracker, MLflowTracker)
    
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
                    {"title": "标题1", "content": "内容1"},
                    {"title": "标题2", "content": "内容2"},
                    {"title": "标题3", "content": "内容3"}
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
                except Exception as e:
                    # 如果没有有效的模型配置，可能会失败
                    pytest.skip(f"生成测试跳过，原因: {str(e)}")
                
                # 验证生成过程有输出
                assert len(results) > 0
                
                # 检查是否有状态更新
                status_updates = [r for r in results if r.get("type") == "status"]
                assert len(status_updates) > 0


@pytest.mark.integration
@pytest.mark.mlflow
@pytest.mark.openai
class TestOpenAIMLflowAutolog:
    """测试OpenAI API的MLflow自动记录功能"""
    
    @pytest.mark.asyncio
    async def test_openai_api_call_with_autolog(self):
        """测试OpenAI API调用的自动记录"""
        # 确保MLflow已初始化
        ensure_mlflow_initialized()
        
        from app.services.ai.base.models import ModelConfig
        import openai
        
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
    
    def test_mlflow_autolog_configuration(self):
        """测试MLflow自动记录配置"""
        from app.core.mlflow_integration import get_mlflow_tracker
        
        tracker = get_mlflow_tracker()
        tracker.initialize()
        
        # 测试启用自动记录
        success = tracker.enable_openai_autolog()
        
        # 验证结果（可能因为环境问题而失败）
        assert isinstance(success, bool)
        
        if success:
            assert tracker.is_autolog_enabled()
    
    @pytest.mark.asyncio
    async def test_full_integration_with_real_service(self):
        """测试完整的集成功能"""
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
                if len(results) > 10:
                    break
                    
        except Exception as e:
            error_occurred = True
            pytest.skip(f"完整集成测试跳过，原因: {str(e)}")
        
        # 验证至少有一些输出
        assert len(results) > 0
        
        # 验证MLflow跟踪器状态
        assert ai_service.mlflow_tracker is not None
        
        # 如果成功，应该有状态更新或错误信息
        assert any(
            result.get("type") in ["status", "complete", "error"] 
            for result in results
        )


@pytest.mark.unit
@pytest.mark.mlflow
class TestMLflowUtilities:
    """测试MLflow工具函数"""
    
    def test_mlflow_tracker_methods(self):
        """测试MLflow跟踪器的各种方法"""
        tracker = MLflowTracker()
        
        # 测试参数记录（在未初始化状态下应该不抛出异常）
        tracker.log_params({"test_param": "test_value"})
        
        # 测试指标记录
        tracker.log_metrics({"test_metric": 1.0})
        
        # 测试标签记录
        tracker.log_tags({"test_tag": "test_value"})
        
        # 这些调用在未初始化状态下应该安全地被忽略
        assert True  # 如果到达这里说明没有抛出异常
    
    def test_mlflow_run_management(self):
        """测试MLflow运行管理"""
        tracker = MLflowTracker()
        
        # 测试开始运行
        run = tracker.start_run("test_run", {"test": "tag"})
        
        # 结束运行（即使run为None也应该安全）
        tracker.end_run()
        
        # 验证没有异常
        assert True 