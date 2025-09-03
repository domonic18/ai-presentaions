"""
应用配置管理模块
统一管理所有配置信息，包括环境变量和文件配置
"""

from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict

from .config_utils import get_workspace_path, get_config_path


class Settings(BaseSettings):
    """应用配置类 - 统一管理所有配置信息"""
    
    # ==================== 基础配置 ====================
    app_name: str = "AI幻灯片助手"
    app_version: str = "1.0.0"
    app_debug: bool = True
    app_env: str = "development"
    
    # ==================== API配置 ====================
    api_v1_str: str = "/api/v1"
    project_name: str = "AI幻灯片助手 API"
    
    # ==================== 数据库配置 ====================
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "ai_ppt_user"
    db_password: str = "ai_ppt_dev_password"
    db_name: str = "ai_ppt_db"
    db_echo: bool = False
    
    # 测试数据库配置
    test_db_name: str = "ai_ppt_test_db"
    
    # ==================== Redis配置 ====================
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # ==================== 安全配置 ====================
    SECRET_KEY: str = "development-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 3600
    
    # ==================== 文件存储配置 ====================
    upload_dir: str = "uploads"
    export_dir: str = "exports"
    images_dir: str = "images"
    temp_dir: str = "temp"
    log_dir: str = "workspace/log"
    
    max_upload_size: int = 10485760  # 10MB
    max_image_size: int = 10485760   # 10MB
    max_batch_upload_count: int = 25  # 批量上传最大文件数量
    
    allowed_extensions: str = "jpg,jpeg,png,gif,pdf,doc,docx,txt,ppt,pptx"
    image_formats: str = "jpg,jpeg,png,gif,bmp,webp"
    
    image_cleanup_days: int = 30  # 图片文件保留天数
    
    # ==================== COS存储配置 ====================
    cos_secret_id: str = ""
    cos_secret_key: str = ""
    cos_region: str = "ap-nanjing"
    cos_bucket: str = ""
    cos_scheme: str = "https"
    
    cos_timeout: int = 30
    cos_max_retries: int = 3
    cos_connection_timeout: int = 10
    
    cos_storage_class: str = "STANDARD"
    cos_encryption_algorithm: str = "AES256"
    cos_encryption_key_id: Optional[str] = None
    
    cos_url_expires: int = 86400
    cos_url_cache_size: int = 1000
    cos_url_cache_ttl: int = 3600
    
    cos_images_prefix: str = "images"
    cos_system_prefix: str = "system"
    cos_temp_prefix: str = "temp"
    
    cos_public_read: bool = False
    cos_user_isolation: bool = True
    
    cos_enable_monitoring: bool = True
    cos_log_requests: bool = True
    
    # ==================== MetaInsight搜索配置 ====================
    meta_insight_dataset_name: str = "ai-presentations"
    meta_insight_app_id: str = ""
    meta_insight_timeout: int = 30
    meta_insight_max_results: int = 100
    meta_insight_default_threshold: int = 50
    
    # ==================== AI模型加密配置 ====================
    models_encryption_key: Optional[str] = None
    
    # ==================== 向量数据库配置 ====================
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection_name: str = "ai_ppt_icons"
    
    # ==================== MLflow配置 ====================
    enable_mlflow: bool = True
    mlflow_tracking_uri: str = "http://localhost:5001"
    mlflow_experiment_name: str = "ai_ppt_experiments"
    
    # ==================== 并行配置 ====================
    parallel_image_generation: bool = True
    max_concurrent_image_tasks: int = 3
    
    # ==================== 日志配置 ====================
    log_level: str = "INFO"
    log_file: str = "backend.log"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    enable_request_logging: bool = True
    enable_business_logging: bool = True
    log_sql_queries: bool = False
    
    # ==================== CORS配置 ====================
    frontend_url: str = "http://localhost:3005"
    cors_origins: str = '["http://localhost:3005", "http://127.0.0.1:3005"]'
    
    # ==================== 验证器 ====================
    @field_validator("allowed_extensions")
    @classmethod
    def split_allowed_extensions(cls, v: str) -> List[str]:
        """将允许的文件扩展名字符串转换为列表"""
        from .config_utils import parse_list_config
        return parse_list_config(v)
    
    @field_validator("image_formats")
    @classmethod
    def split_image_formats(cls, v: str) -> List[str]:
        """将图片格式字符串转换为列表"""
        from .config_utils import parse_list_config
        return parse_list_config(v)
    
    @field_validator("cors_origins")
    @classmethod
    def parse_cors_origins(cls, v: str) -> List[str]:
        """解析CORS origins配置"""
        from .config_utils import parse_json_config
        return parse_json_config(v)
    
    # ==================== 计算属性 ====================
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
    
    @property
    def redis_url(self) -> str:
        """构建Redis连接URL"""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
    
    @property
    def chroma_url(self) -> str:
        """构建ChromaDB连接URL"""
        return f"http://{self.chroma_host}:{self.chroma_port}"
    
    @property
    def absolute_upload_dir(self) -> str:
        """获取绝对上传目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.upload_dir))
    
    @property
    def absolute_export_dir(self) -> str:
        """获取绝对导出目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.export_dir))
    
    @property
    def absolute_images_dir(self) -> str:
        """获取绝对图片目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.images_dir))
    
    @property
    def absolute_temp_dir(self) -> str:
        """获取绝对临时目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.temp_dir))
    
    @property
    def absolute_log_dir(self) -> str:
        """获取绝对日志目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.log_dir))
    
    @property
    def workspace_dir(self) -> str:
        """获取workspace目录路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path())

    @property
    def cos_enabled(self) -> bool:
        """检查COS是否启用"""
        return bool(self.cos_secret_id and self.cos_secret_key and self.cos_bucket)
    
    @property
    def absolute_log_file(self) -> str:
        """获取绝对日志文件路径"""
        from .config_utils import get_workspace_path
        return str(get_workspace_path(self.log_dir) / self.log_file)
    
    @property
    def absolute_models_config_file(self) -> str:
        """获取绝对模型配置文件路径"""
        from .config_utils import get_config_path
        return str(get_config_path(self.models_config_file))
    
    model_config = ConfigDict(
        env_file=get_config_path(".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow",
        validate_default=True
    )


def get_settings() -> Settings:
    """获取应用配置实例"""
    # 在获取配置前加载COS环境变量
    from .config_utils import load_env_file, get_config_path
    cos_env_file = get_config_path(".env.cos")
    load_env_file(cos_env_file, ["COS_SECRET_ID", "COS_SECRET_KEY", "COS_BUCKET"])
    
    return Settings()


# 全局配置实例
settings = get_settings()