"""
提供商名称映射配置
使用统一的配置系统，避免前后端配置重复
"""

from .provider_config import provider_config


def get_provider_type(provider_name: str) -> str:
    """
    根据提供商名称获取实际的提供商类型

    Args:
        provider_name: 前端显示的提供商名称

    Returns:
        str: 后端实际的提供商类型
    """
    return provider_config.get_provider_type(provider_name)
