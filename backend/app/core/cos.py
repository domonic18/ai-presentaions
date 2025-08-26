"""
腾讯云COS配置管理模块
统一管理COS连接参数和配置
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


# 手动加载环境变量
env_file = Path(__file__).parent.parent.parent.parent / "config" / ".env.cos"
if env_file.exists():
    print(f"加载COS环境变量文件: {env_file}")
    with open(env_file, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            os.environ[key] = value


class COSSettings(BaseSettings):
    """腾讯云COS配置类"""
    
    # 基础连接配置
    cos_secret_id: str = Field(default=os.environ.get("COS_SECRET_ID", ""), description="腾讯云COS SecretId")
    cos_secret_key: str = Field(default=os.environ.get("COS_SECRET_KEY", ""), description="腾讯云COS SecretKey")
    cos_region: str = Field(default=os.environ.get("COS_REGION", "ap-beijing"), description="COS地域")
    cos_bucket: str = Field(default=os.environ.get("COS_BUCKET", ""), description="COS存储桶名称")
    cos_scheme: str = Field(default=os.environ.get("COS_SCHEME", "https"), description="连接协议")
    
    # 连接配置
    cos_timeout: int = Field(default=int(os.environ.get("COS_TIMEOUT", "30")), description="连接超时时间（秒）")
    cos_max_retries: int = Field(default=int(os.environ.get("COS_MAX_RETRIES", "3")), description="最大重试次数")
    cos_connection_timeout: int = Field(default=int(os.environ.get("COS_CONNECTION_TIMEOUT", "10")), description="连接建立超时时间（秒）")
    
    # 存储配置
    cos_storage_class: str = Field(default=os.environ.get("COS_STORAGE_CLASS", "STANDARD"), description="存储类型")
    cos_encryption_algorithm: str = Field(default=os.environ.get("COS_ENCRYPTION_ALGORITHM", "AES256"), description="加密算法")
    cos_encryption_key_id: Optional[str] = Field(default=os.environ.get("COS_ENCRYPTION_KEY_ID"), description="加密密钥ID")
    
    # URL配置
    cos_url_expires: int = Field(default=int(os.environ.get("COS_URL_EXPIRES", "3600")), description="预签名URL过期时间（秒）")
    cos_url_cache_size: int = Field(default=int(os.environ.get("COS_URL_CACHE_SIZE", "1000")), description="URL缓存大小")
    cos_url_cache_ttl: int = Field(default=int(os.environ.get("COS_URL_CACHE_TTL", "3600")), description="URL缓存过期时间（秒）")
    
    # 存储路径配置
    cos_images_prefix: str = Field(default=os.environ.get("COS_IMAGES_PREFIX", "images"), description="图片存储前缀")
    cos_system_prefix: str = Field(default=os.environ.get("COS_SYSTEM_PREFIX", "system"), description="系统文件前缀")
    cos_temp_prefix: str = Field(default=os.environ.get("COS_TEMP_PREFIX", "temp"), description="临时文件前缀")
    
    # 权限配置
    cos_public_read: bool = Field(default=os.environ.get("COS_PUBLIC_READ", "false").lower() == "true", description="是否允许公共读取")
    cos_user_isolation: bool = Field(default=os.environ.get("COS_USER_ISOLATION", "true").lower() == "true", description="是否启用用户隔离")
    
    # 监控配置
    cos_enable_monitoring: bool = Field(default=os.environ.get("COS_ENABLE_MONITORING", "true").lower() == "true", description="是否启用监控")
    cos_log_requests: bool = Field(default=os.environ.get("COS_LOG_REQUESTS", "true").lower() == "true", description="是否记录请求日志")
    
    model_config = {
        "case_sensitive": False,
        "extra": "ignore"
    }
    
    @property
    def endpoint(self) -> str:
        """构建COS端点URL"""
        return f"{self.cos_bucket}.cos.{self.cos_region}.myqcloud.com"
    
    @property
    def base_url(self) -> str:
        """构建基础访问URL"""
        return f"{self.cos_scheme}://{self.endpoint}"
    
    @property
    def encryption_config(self) -> Dict[str, Any]:
        """获取加密配置"""
        if not self.cos_encryption_key_id:
            return {}
        
        return {
            "ServerSideEncryption": self.cos_encryption_algorithm,
            "SSECustomerKey": self.cos_encryption_key_id
        }
    
    @property
    def upload_headers(self) -> Dict[str, str]:
        """获取上传头部信息"""
        headers = {
            "Cache-Control": "max-age=2592000",  # 30天缓存
            "Content-Disposition": "inline",
            "x-cos-meta-uploaded-by": "ai-presentation-system",
            "x-cos-meta-storage-class": self.cos_storage_class
        }
        
        # 添加加密头部
        if self.cos_encryption_key_id:
            headers.update(self.encryption_config)
        
        return headers
    
    def get_storage_path(self, user_id: str, date_str: str, filename: str) -> str:
        """生成存储路径"""
        return f"{self.cos_images_prefix}/{user_id}/{date_str}/{filename}"
    
    def get_system_path(self, category: str, filename: str) -> str:
        """生成系统文件路径"""
        return f"{self.cos_system_prefix}/{category}/{filename}"
    
    def get_temp_path(self, filename: str) -> str:
        """生成临时文件路径"""
        return f"{self.cos_temp_prefix}/{filename}"
    
    def validate_config(self) -> bool:
        """验证配置完整性"""
        required_fields = ["cos_secret_id", "cos_secret_key", "cos_bucket"]
        
        for field in required_fields:
            if not getattr(self, field):
                return False
        
        return True


def get_cos_settings() -> COSSettings:
    """获取COS配置实例"""
    return COSSettings()


# 全局COS配置实例
cos_settings = get_cos_settings()

# 兼容性配置字典（用于现有代码）
COS_CONFIG = {
    'SECRET_ID': cos_settings.cos_secret_id,
    'SECRET_KEY': cos_settings.cos_secret_key,
    'REGION': cos_settings.cos_region,
    'BUCKET': cos_settings.cos_bucket,
    'SCHEME': cos_settings.cos_scheme,
    'TIMEOUT': cos_settings.cos_timeout,
    'MAX_RETRIES': cos_settings.cos_max_retries,
    'ENCRYPTION': {
        'enabled': bool(cos_settings.cos_encryption_key_id),
        'algorithm': cos_settings.cos_encryption_algorithm,
        'key_id': cos_settings.cos_encryption_key_id
    }
}
