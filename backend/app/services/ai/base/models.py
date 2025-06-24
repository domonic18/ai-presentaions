"""
AI模型配置类
"""

import openai
from typing import Dict, Any


class ModelConfig:
    """AI模型配置类"""
    
    def __init__(self, config_dict: Dict[str, Any]):
        self.name = config_dict.get("name", "")
        self.api_key = config_dict.get("api_key", "")
        self.base_url = config_dict.get("base_url", "https://api.openai.com/v1")
        self.enabled = config_dict.get("enabled", True)
        self.provider = config_dict.get("provider", "openai")
        self.description = config_dict.get("description", "")
    
    def get_client(self) -> openai.AsyncOpenAI:
        """获取异步OpenAI客户端"""
        return openai.AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        ) 