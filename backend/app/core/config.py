"""
应用配置管理模块
统一管理环境变量和应用配置
"""

import json
import os
from typing import Any, Dict, List, Optional

from pydantic_settings import BaseSettings
from pydantic import field_validator, ConfigDict


class Settings(BaseSettings):
    """应用配置类"""
    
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
    upload_dir: str = "./workspace/uploads"
    max_upload_size: int = 10485760  # 10MB
    allowed_extensions: str = "jpg,jpeg,png,gif,pdf,doc,docx,txt,ppt,pptx"
    
    @field_validator("allowed_extensions")
    @classmethod
    def split_allowed_extensions(cls, v: str) -> List[str]:
        """将允许的文件扩展名字符串转换为列表"""
        return [ext.strip().lower() for ext in v.split(",")]
    
    # AI模型配置
    text_models: str = "[]"
    image_models: str = "[]"
    embedding_models: str = "[]"
    
    @field_validator("text_models", "image_models", "embedding_models")
    @classmethod
    def parse_model_config(cls, v: str) -> List[Dict[str, Any]]:
        """解析AI模型配置JSON字符串"""
        try:
            return json.loads(v) if v else []
        except json.JSONDecodeError:
            return []
    
    # 向量数据库配置
    chroma_host: str = "localhost"
    chroma_port: int = 8001
    chroma_collection_name: str = "ai_ppt_icons"
    
    @property
    def chroma_url(self) -> str:
        """构建ChromaDB连接URL"""
        return f"http://{self.chroma_host}:{self.chroma_port}"
    
    # MLflow配置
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
    frontend_url: str = "http://localhost:3000"
    cors_origins: str = '["http://localhost:3000", "http://127.0.0.1:3000"]'
    
    @field_validator("cors_origins")
    @classmethod
    def parse_cors_origins(cls, v: str) -> List[str]:
        """解析CORS origins配置"""
        try:
            return json.loads(v) if v else []
        except json.JSONDecodeError:
            return ["http://localhost:3000"]
    
    model_config = ConfigDict(
        env_file=".env",
        case_sensitive=False
    )


def get_settings() -> Settings:
    """获取应用配置实例"""
    return Settings()


# 全局配置实例
settings = get_settings() 