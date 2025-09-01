"""
响应处理工具类
提供通用的响应处理功能
"""

from typing import Dict, Any
import time


def extract_basic_metadata(api_params: Dict[str, Any]) -> Dict[str, Any]:
    """
    提取基础元数据

    Args:
        api_params: API参数

    Returns:
        Dict[str, Any]: 基础元数据
    """
    return {
        'size': api_params.get('size'),
        'quality': api_params.get('quality'),
        'model': api_params.get('model'),
        'created': int(time.time())
    }


def extract_basic_metadata_from_params(api_params: Dict[str, Any]) -> Dict[str, Any]:
    """
    从参数中提取基础元数据（兼容不同参数结构）

    Args:
        api_params: API参数

    Returns:
        Dict[str, Any]: 基础元数据
    """
    metadata = {
        'model': api_params.get('model'),
        'created': int(time.time())
    }

    # 处理不同参数结构
    if 'size' in api_params:
        metadata['size'] = api_params['size']
    elif 'parameters' in api_params and 'size' in api_params['parameters']:
        metadata['size'] = api_params['parameters']['size']

    if 'quality' in api_params:
        metadata['quality'] = api_params['quality']
    elif 'parameters' in api_params and 'quality' in api_params['parameters']:
        metadata['quality'] = api_params['parameters']['quality']

    return metadata
