"""
提供商名称映射配置
将前端显示的提供商名称映射到后端实际的提供商类型
"""

from typing import Dict

# 提供商名称映射配置
# 前端显示名称 -> 后端提供商类型
PROVIDER_NAME_MAPPING: Dict[str, str] = {
    # OpenAI 兼容提供商
    "OpenAI": "openai",
    "OpenAI Compatible": "openai",

    # 通义千问提供商
    "通义千问": "qwen",
}

def get_provider_type(provider_name: str) -> str:
    """
    根据提供商名称获取实际的提供商类型

    Args:
        provider_name: 前端显示的提供商名称

    Returns:
        str: 后端实际的提供商类型
    """
    # 首先检查精确匹配
    if provider_name in PROVIDER_NAME_MAPPING:
        return PROVIDER_NAME_MAPPING[provider_name]

    # 然后检查小写匹配
    lower_name = provider_name.lower()
    for frontend_name, backend_type in PROVIDER_NAME_MAPPING.items():
        if frontend_name.lower() == lower_name:
            return backend_type

    # 默认使用openai兼容接口（大多数自定义提供商都使用OpenAI兼容API）
    return "openai"
