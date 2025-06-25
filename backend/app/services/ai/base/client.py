"""
基础AI客户端，封装MLflow追踪
"""

from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.mlflow_integration import get_mlflow_tracker
from app.core.logging import get_logger
from .models import ModelConfig

logger = get_logger(__name__)


class BaseAIClient:
    """基础AI客户端，封装MLflow追踪和模型管理"""
    
    def __init__(self):
        self.mlflow_tracker = get_mlflow_tracker()
        self._initialize_mlflow()
        self._load_model_configs()
        
    def _initialize_mlflow(self):
        """初始化MLflow跟踪"""
        try:
            self.mlflow_tracker.initialize()
            
            if self.mlflow_tracker.is_initialized:
                self.mlflow_tracker.enable_openai_autolog()
                logger.info(
                    message="MLflow跟踪已启用",
                    extra_data={
                        "tracking_uri": settings.mlflow_tracking_uri,
                        "experiment_name": settings.mlflow_experiment_name,
                        "autolog_enabled": self.mlflow_tracker.autolog_enabled
                    },
                    operation="ai_client_mlflow_init"
                )
            else:
                logger.warning(
                    message="MLflow跟踪未能初始化，将在没有跟踪的情况下运行",
                    operation="ai_client_mlflow_init_failed"
                )
        except Exception as e:
            logger.error(
                message="初始化MLflow跟踪时出现错误",
                operation="ai_client_mlflow_init_error",
                exception=e
            )
    
    def _load_model_configs(self):
        """加载模型配置"""
        self.text_models = [
            ModelConfig(config) for config in settings.text_models 
            if config.get("enabled", True)
        ]
        self.image_models = [
            ModelConfig(config) for config in settings.image_models 
            if config.get("enabled", True)
        ]
        
        self.default_text_model = self.text_models[0] if self.text_models else None
        self.default_image_model = self.image_models[0] if self.image_models else None
        
        # 添加调试日志
        logger.info(
            message="AI模型配置加载完成",
            extra_data={
                "text_models_count": len(self.text_models),
                "text_models": [model.name for model in self.text_models],
                "default_text_model": self.default_text_model.name if self.default_text_model else None,
                "image_models_count": len(self.image_models),
                "default_image_model": self.default_image_model.name if self.default_image_model else None
            },
            operation="ai_models_config_loaded"
        )
    
    def get_text_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取文本模型"""
        return self._find_model_config(model_name, "text")

    def get_image_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取图像模型"""
        return self._find_model_config(model_name, "image")
    
    def _find_model_config(self, model_name: str, model_type: str) -> Optional[ModelConfig]:
        """查找指定模型配置"""
        models = self.text_models if model_type == "text" else self.image_models
        for model in models:
            if model.name == model_name:
                return model
        return None

    def get_available_models(self) -> Dict[str, Any]:
        """获取可用模型列表"""
        return {
            "text_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled
                }
                for model in self.text_models
            ],
            "image_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled
                }
                for model in self.image_models
            ],
            "embedding_models": [],
            "defaults": getattr(settings, 'model_defaults', {})
        } 