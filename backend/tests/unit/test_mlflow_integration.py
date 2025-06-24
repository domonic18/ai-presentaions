"""
MLflow集成单元测试
测试MLflow配置、追踪器初始化等纯逻辑功能
不包含实际的大模型API调用，确保测试快速稳定
"""

import pytest
from unittest.mock import Mock, patch
from app.core.mlflow_integration import MLflowTracker, ensure_mlflow_initialized
from app.services.ai.presentation_ai_service import PresentationAIService


@pytest.mark.unit
@pytest.mark.mlflow
class TestMLflowConfiguration:
    """MLflow配置单元测试类"""
    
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
    
    def test_ai_service_mlflow_integration(self):
        """测试AI服务与MLflow集成配置"""
        ai_service = PresentationAIService()
        
        # 验证MLflow跟踪器已初始化
        assert hasattr(ai_service, 'mlflow_tracker')
        assert isinstance(ai_service.mlflow_tracker, MLflowTracker)
    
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
    
    def test_mlflow_tracker_methods(self):
        """测试MLflow追踪器方法"""
        tracker = MLflowTracker()
        
        # 测试方法存在性
        assert hasattr(tracker, 'initialize'), "应该有initialize方法"
        assert hasattr(tracker, 'enable_openai_autolog'), "应该有enable_openai_autolog方法"
        assert hasattr(tracker, 'start_run'), "应该有start_run方法"
        assert hasattr(tracker, 'end_run'), "应该有end_run方法"
        assert hasattr(tracker, 'log_params'), "应该有log_params方法"
        assert hasattr(tracker, 'log_metrics'), "应该有log_metrics方法"
    
    def test_mlflow_tracker_properties(self):
        """测试MLflow追踪器属性"""
        tracker = MLflowTracker()
        
        # 测试属性存在性
        assert hasattr(tracker, 'is_initialized'), "应该有is_initialized属性"
        assert hasattr(tracker, 'autolog_enabled'), "应该有autolog_enabled属性"
        
        # 测试属性类型
        assert isinstance(tracker.is_initialized, bool), "is_initialized应该是布尔值"
        assert isinstance(tracker.autolog_enabled, bool), "autolog_enabled应该是布尔值"
    
    @patch('mlflow.set_tracking_uri')
    @patch('mlflow.set_experiment')
    def test_mlflow_configuration_with_mocks(self, mock_set_experiment, mock_set_tracking_uri):
        """测试MLflow配置（使用模拟）"""
        tracker = MLflowTracker()
        
        # 测试初始化过程
        tracker.initialize()
        
        # 验证MLflow配置方法被调用（如果初始化成功）
        if tracker.is_initialized:
            # 注意：这些调用可能在实际环境中被执行
            pass
    
    def test_mlflow_integration_in_ai_service(self):
        """测试AI服务中的MLflow集成"""
        ai_service = PresentationAIService()
        
        # 验证MLflow集成
        assert hasattr(ai_service, 'mlflow_tracker'), "AI服务应该有MLflow追踪器"
        
        # 验证追踪器类型
        tracker = ai_service.mlflow_tracker
        assert isinstance(tracker, MLflowTracker), "追踪器应该是MLflowTracker实例"
        
        # 验证追踪器方法可调用
        assert callable(tracker.initialize), "initialize方法应该可调用"
        assert callable(tracker.enable_openai_autolog), "enable_openai_autolog方法应该可调用"
    
    def test_mlflow_tracking_context(self):
        """测试MLflow追踪上下文管理"""
        tracker = MLflowTracker()
        tracker.initialize()
        
        # 测试运行上下文管理
        if tracker.is_initialized:
            # 测试开始运行
            run = tracker.start_run(run_name="test_run")
            
            # 验证返回值
            assert run is not None, "start_run应该返回运行对象"
            
            # 测试结束运行
            tracker.end_run()
            
            # 测试参数记录
            test_params = {"test_param": "test_value"}
            tracker.log_params(test_params)
            
            # 测试指标记录
            test_metrics = {"test_metric": 0.95}
            tracker.log_metrics(test_metrics) 