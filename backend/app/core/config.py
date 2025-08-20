"""
应用配置管理模块
统一管理环境变量和应用配置
"""

import json
from typing import Any, Dict, List, Optional
from pathlib import Path

from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict


class Settings(BaseSettings):
    """应用配置类
    
    统一从项目根目录的.env文件加载所有配置
    配置文件路径: <项目根目录>/.env
    """
    
    # 基础配置
    app_name: str = "AI幻灯片助手"
    app_version: str = "1.0.0"
    app_debug: bool = True
    app_env: str = "development"
    
    # API配置
    api_v1_str: str = "/api/v1"
    project_name: str = "AI幻灯片助手 API"
    
    # 数据库配置
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "ai_ppt_user"
    db_password: str = "ai_ppt_dev_password"
    db_name: str = "ai_ppt_db"
    db_echo: bool = False  # 控制是否输出SQL语句到日志
    
    # 测试数据库配置
    test_db_name: str = "ai_ppt_test_db"
    
    @property
    def database_url(self) -> str:
        """构建数据库连接URL"""
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    @property
    def async_database_url(self) -> str:
        """构建异步数据库连接URL"""
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    @property
    def test_database_url(self) -> str:
        """构建测试数据库连接URL"""
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.test_db_name}"
    
    @property
    def async_test_database_url(self) -> str:
        """构建异步测试数据库连接URL"""
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.test_db_name}"
    
    # Redis配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    @property
    def redis_url(self) -> str:
        """构建Redis连接URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    # 安全配置
    SECRET_KEY: str = "development-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 3600
    
    # 文件存储配置
    upload_dir: str = "../workspace/uploads"
    export_dir: str = "../workspace/exports"
    max_upload_size: int = 10485760  # 10MB
    allowed_extensions: str = "jpg,jpeg,png,gif,pdf,doc,docx,txt,ppt,pptx"
    
    # 图片存储配置
    images_dir: str = "../workspace/images"
    max_image_size: int = 10485760  # 10MB
    image_formats: str = "jpg,jpeg,png,gif,bmp,webp"
    image_cleanup_days: int = 30  # 图片文件保留天数
    
    @property
    def workspace_dir(self) -> str:
        """获取workspace目录的绝对路径"""
        project_root = Path(__file__).parent.parent.parent.parent
        return str(project_root / "workspace")
    
    @field_validator("allowed_extensions")
    @classmethod
    def split_allowed_extensions(cls, v: str) -> List[str]:
        """将允许的文件扩展名字符串转换为列表"""
        return [ext.strip().lower() for ext in v.split(",")]
    
    # AI模型配置文件路径（已弃用，改为数据库配置）
    models_config_file: str = "config/models.yaml"
    # 模型密钥加密主密钥（用于对API Key进行对称加密存储）
    models_encryption_key: Optional[str] = None
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 在初始化时计算绝对路径
        project_root = Path(__file__).parent.parent.parent.parent
        self.models_config_file = str(project_root / "config" / "models.yaml")
        # 确保workspace路径指向项目根目录
        self.upload_dir = str(project_root / "workspace" / "uploads")
        self.export_dir = str(project_root / "workspace" / "exports")
        self.images_dir = str(project_root / "workspace" / "images")
        self.log_file = str(project_root / "workspace" / "log" / "backend.log")
        # 如果未显式配置加密Key，则回退从 SECRET_KEY 派生（开发便捷）
        if not self.models_encryption_key and self.SECRET_KEY:
            # 取固定前缀拼接后再进行base64以兼容Fernet密钥长度要求（32字节）
            import base64, hashlib
            raw = hashlib.sha256(self.SECRET_KEY.encode("utf-8")).digest()
            self.models_encryption_key = base64.urlsafe_b64encode(raw).decode("utf-8")
    
    # 以下为旧的 YAML 方案相关环境变量（已弃用）
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    hk33smart_api_key: Optional[str] = None
    silicon_api_key: Optional[str] = None
    
    def load_models_config(self) -> Dict[str, Any]:
        """已弃用：为兼容旧引用保留，返回空配置"""
        return {
            "text_models": [],
            "image_models": [],
            "embedding_models": [],
            "defaults": {},
        }
    
    @property
    def text_models(self) -> List[Dict[str, Any]]:
        """已弃用：改为数据库加载"""
        return []
    
    @property
    def image_models(self) -> List[Dict[str, Any]]:
        return []
    
    @property
    def embedding_models(self) -> List[Dict[str, Any]]:
        return []
    
    @property
    def model_defaults(self) -> Dict[str, str]:
        return {}
    
    # 向量数据库配置
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection_name: str = "ai_ppt_icons"
    
    @property
    def chroma_url(self) -> str:
        """构建ChromaDB连接URL"""
        return f"http://{self.chroma_host}:{self.chroma_port}"
    
    # MLflow配置
    enable_mlflow: bool = True  # 是否启用MLflow跟踪
    mlflow_tracking_uri: str = "http://localhost:5001"
    mlflow_experiment_name: str = "ai_ppt_experiments"
    
    # 并行配置
    parallel_image_generation: bool = True
    max_concurrent_image_tasks: int = 3
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "../workspace/log/backend.log"  # 输出到项目根目录的workspace
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # 业务日志配置
    enable_request_logging: bool = True  # 是否启用请求日志
    enable_business_logging: bool = True  # 是否启用业务日志
    log_sql_queries: bool = False  # 是否记录SQL查询（仅调试时使用）
    
    # CORS配置
    frontend_url: str = "http://localhost:3005"
    cors_origins: str = '["http://localhost:3005", "http://127.0.0.1:3005"]'
    
    @field_validator("cors_origins")
    @classmethod
    def parse_cors_origins(cls, v: str) -> List[str]:
        """解析CORS origins配置"""
        try:
            return json.loads(v) if v else []
        except json.JSONDecodeError:
            return ["http://localhost:3005"]
    
    model_config = ConfigDict(
        # 统一从 config/.env 文件读取配置（容器场景由 Compose 注入，无需此文件）
        env_file="../../config/.env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        # 允许额外的字段（用于兼容性）
        extra="allow",
        # 验证默认值
        validate_default=True
    )


def get_settings() -> Settings:
    """获取应用配置实例"""
    return Settings()


# 全局配置实例
settings = get_settings() 