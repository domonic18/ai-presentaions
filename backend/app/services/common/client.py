"""
基础AI客户端，封装MLflow追踪
"""

from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.mlflow_tracker import get_mlflow_tracker
from app.core.logging import get_logger
from .models import ModelConfig
from app.db.database import AsyncSessionLocal, SessionLocal
from app.repositories.ai_model import AIModelRepository
from app.utils.crypto import decrypt_string
from app.models.ai_model import AIModel

logger = get_logger(__name__)


class BaseAIClient:
    """基础AI客户端，封装MLflow追踪和模型管理"""
    
    def __init__(self):
        self.mlflow_tracker = get_mlflow_tracker()
        # 初始化属性避免 linter 警告
        self.text_models: List[ModelConfig] = []
        self.image_models: List[ModelConfig] = []
        self.default_text_model: Optional[ModelConfig] = None
        self.default_image_model: Optional[ModelConfig] = None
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
        """仅从数据库加载模型配置"""
        self.text_models = []
        self.image_models = []
        
        # 从数据库读取配置（唯一数据源）: 在有事件循环时用同步查询回退
        try:
            import asyncio
            running_loop = None
            try:
                running_loop = asyncio.get_running_loop()
            except RuntimeError:
                running_loop = None

            if running_loop is None:
                # 无事件循环，使用异步方式
                async def load_from_db_async():
                    async with AsyncSessionLocal() as session:
                        repo = AIModelRepository(session)
                        return await repo.list()

                db_models = asyncio.run(load_from_db_async())
            else:
                # 有事件循环，使用同步会话读取
                with SessionLocal() as session:
                    db_models = session.query(AIModel).all()

            if not db_models:
                return

            text_models: List[ModelConfig] = []
            image_models: List[ModelConfig] = []
            default_text_model: Optional[ModelConfig] = None
            default_image_model: Optional[ModelConfig] = None
            
            for m in db_models:
                cfg = ModelConfig({
                    "name": m.name,
                    "api_key": "",  # 先置空，下面解密注入
                    "base_url": m.base_url,
                    "enabled": m.enabled,
                    "provider": m.provider,
                    "description": m.description or "",
                    "temperature": m.temperature,
                    "max_tokens": m.max_tokens,
                    "quality": m.quality,
                    "size": m.size,
                    "is_default": m.is_default,  # 添加 is_default 字段
                })
                # 注入解密后的 api_key（如存在）
                if getattr(m, "encrypted_api_key", None) and settings.models_encryption_key:
                    try:
                        cfg.api_key = decrypt_string(m.encrypted_api_key, settings.models_encryption_key)
                    except Exception:
                        cfg.api_key = ""
                
                if m.model_type == "text":
                    text_models.append(cfg)
                    if m.is_default and m.enabled:
                        default_text_model = cfg
                elif m.model_type == "image":
                    image_models.append(cfg)
                    if m.is_default and m.enabled:
                        default_image_model = cfg
            
            self.text_models = text_models
            self.image_models = image_models
            
            # 设置默认模型：优先使用标记为默认的模型，如果没有则使用第一个启用的模型
            self.default_text_model = default_text_model or next((m for m in text_models if m.enabled), None)
            self.default_image_model = default_image_model or next((m for m in image_models if m.enabled), None)
            
            # # 添加调试日志
            # logger.info(
            #     message="AI模型配置加载完成",
            #     extra_data={
            #         "text_models_count": len(self.text_models),
            #         "text_models": [model.name for model in self.text_models],
            #         "default_text_model": self.default_text_model.name if self.default_text_model else None,
            #         "image_models_count": len(self.image_models),
            #         "image_models": [model.name for model in self.image_models],
            #         "default_image_model": self.default_image_model.name if self.default_image_model else None
            #     },
            #     operation="ai_models_config_loaded"
            # )
            
        except Exception as e:
            logger.error(
                message="从数据库加载模型配置失败，无可用模型",
                extra_data={"error": str(e)},
                operation="ai_models_db_load_failed",
                exception=e,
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
        # 使用正确的默认模型名称
        defaults = {
            "text_model": self.default_text_model.name if self.default_text_model else None,
            "image_model": self.default_image_model.name if self.default_image_model else None,
            "embedding_model": None,
        }
        return {
            "text_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled,
                    "is_default": getattr(model, 'is_default', False),
                }
                for model in self.text_models
            ],
            "image_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled,
                    "is_default": getattr(model, 'is_default', False),
                }
                for model in self.image_models
            ],
            "embedding_models": [],
            "defaults": defaults,
        }