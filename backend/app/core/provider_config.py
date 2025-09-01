"""
提供商配置加载器
从共享配置文件加载提供商配置，避免前后端配置重复
"""

import json
import os
from typing import Dict, Any, List
from pathlib import Path


class ProviderConfig:
    """提供商配置管理器"""
    
    _config: Dict[str, Any] = None
    
    @classmethod
    def load_config(cls) -> Dict[str, Any]:
        """加载提供商配置文件"""
        if cls._config is not None:
            return cls._config
        
        config_path = Path(__file__).parent.parent.parent.parent / "config" / "providers.json"
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                cls._config = json.load(f)
            return cls._config
        except FileNotFoundError:
            # 如果配置文件不存在，返回默认配置
            cls._config = cls._get_default_config()
            return cls._config
        except json.JSONDecodeError as e:
            raise ValueError(f"提供商配置文件格式错误: {e}")
    
    @classmethod
    def _get_default_config(cls) -> Dict[str, Any]:
        """获取默认配置（兼容性备用）"""
        return {
            "providerMappings": {
                "OpenAI": "openai",
                "OpenAI Compatible": "openai",
                "通义千问": "qwen"
            },
            "providerMetadata": {
                "openai": {
                    "displayName": "OpenAI Compatible",
                    "description": "OpenAI兼容接口",
                    "supportedModels": ["dall-e-3", "dall-e-2"]
                },
                "qwen": {
                    "displayName": "通义千问", 
                    "description": "阿里云通义千问",
                    "supportedModels": ["qwen-image", "qwen-image-vl", "tongyi-image"]
                }
            },
            "frontendProviders": [
                "OpenAI", "OpenAI Compatible", "通义千问"
            ]
        }
    
    @classmethod
    def get_provider_type(cls, provider_name: str) -> str:
        """根据提供商名称获取实际的提供商类型"""
        config = cls.load_config()
        
        # 首先检查精确匹配
        if provider_name in config['providerMappings']:
            return config['providerMappings'][provider_name]
        
        # 然后检查小写匹配
        lower_name = provider_name.lower()
        for frontend_name, backend_type in config['providerMappings'].items():
            if frontend_name.lower() == lower_name:
                return backend_type
        
        # 默认使用openai兼容接口
        return "openai"
    
    @classmethod
    def get_frontend_providers(cls) -> List[str]:
        """获取前端显示的提供商列表"""
        config = cls.load_config()
        return config.get('frontendProviders', [])
    
    @classmethod
    def get_provider_metadata(cls, provider_type: str) -> Dict[str, Any]:
        """获取提供商元数据"""
        config = cls.load_config()
        return config['providerMetadata'].get(provider_type, {})
    
    @classmethod
    def get_all_provider_mappings(cls) -> Dict[str, str]:
        """获取所有提供商映射"""
        config = cls.load_config()
        return config['providerMappings']


# 创建全局实例
provider_config = ProviderConfig()