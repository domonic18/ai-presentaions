"""
数据压缩工具 - 支持gzip压缩和Base64编码
"""

import gzip
import base64
import json
from typing import Any, Dict, Optional
from app.core.logging import get_logger

logger = get_logger(__name__)


class CompressionError(Exception):
    """压缩解压错误"""
    pass


def compress_data(data: Any, threshold: int = 1024) -> str:
    """
    压缩数据，超过阈值时使用gzip压缩
    
    Args:
        data: 要压缩的数据（支持字典、列表、字符串等）
        threshold: 压缩阈值(字节)，大于此值才进行压缩
        
    Returns:
        str: 压缩后的字符串（原始JSON或Base64编码的gzip数据）
    """
    try:
        # 转换为JSON字符串
        if not isinstance(data, str):
            json_str = json.dumps(data, ensure_ascii=False)
        else:
            json_str = data
        
        # 检查是否需要进行压缩
        json_bytes = json_str.encode('utf-8')
        if len(json_bytes) <= threshold:
            return json_str
        
        # 使用gzip压缩
        compressed = gzip.compress(json_bytes)
        
        # Base64编码
        encoded = base64.b64encode(compressed).decode('ascii')
        
        logger.debug("数据压缩成功", 
                   extra_data={
                       "original_size": len(json_bytes),
                       "compressed_size": len(encoded),
                       "compression_ratio": len(encoded) / len(json_bytes) if json_bytes else 0
                   })
        
        return encoded
        
    except Exception as e:
        logger.warning("数据压缩失败，返回原始数据", 
                     extra_data={"error": str(e)}, exception=e)
        # 压缩失败时返回原始JSON
        if not isinstance(data, str):
            return json.dumps(data, ensure_ascii=False)
        return data


def decompress_data(compressed_data: str) -> Any:
    """
    解压数据，自动检测压缩格式
    
    Args:
        compressed_data: 压缩后的数据
        
    Returns:
        Any: 解压后的原始数据
    """
    try:
        # 尝试解析为JSON（未压缩的数据）
        try:
            return json.loads(compressed_data)
        except json.JSONDecodeError:
            pass
        
        # 尝试Base64解码和解压
        try:
            # Base64解码
            compressed_bytes = base64.b64decode(compressed_data)
            
            # gzip解压
            decompressed_bytes = gzip.decompress(compressed_bytes)
            
            # JSON解析
            
            decompressed_str = decompressed_bytes.decode('utf-8')
            result = json.loads(decompressed_str)
            
            logger.debug("数据解压成功", 
                       extra_data={"compressed_size": len(compressed_data)})
            
            return result
            
        except (base64.binascii.Error, gzip.BadGzipFile, UnicodeDecodeError) as e:
            # 如果解压失败，尝试作为普通字符串返回
            logger.warning("数据解压失败，返回原始字符串", 
                         extra_data={"error": str(e)}, exception=e)
            return compressed_data
            
    except Exception as e:
        logger.error("数据解压过程中发生未知错误", 
                   extra_data={"error": str(e)}, exception=e)
        raise CompressionError(f"解压失败: {str(e)}") from e


def is_compressed(data: str) -> bool:
    """
    判断数据是否被压缩
    
    Args:
        data: 要检查的数据
        
    Returns:
        bool: 是否被压缩
    """
    try:
        # 尝试解析为JSON，成功则未压缩
        json.loads(data)
        return False
    except json.JSONDecodeError:
        # 可能是压缩数据或无效JSON
        try:
            # 尝试Base64解码
            base64.b64decode(data)
            return True
        except (base64.binascii.Error, ValueError):
            return False


def get_compression_info(data: str) -> Dict[str, Any]:
    """
    获取压缩信息
    
    Args:
        data: 要分析的数据
        
    Returns:
        Dict: 压缩信息
    """
    try:
        if is_compressed(data):
            compressed_bytes = base64.b64decode(data)
            decompressed_bytes = gzip.decompress(compressed_bytes)
            
            return {
                'compressed': True,
                'original_size': len(decompressed_bytes),
                'compressed_size': len(data),
                'compression_ratio': len(data) / len(decompressed_bytes) if decompressed_bytes else 0,
                'savings_percentage': (1 - len(data) / len(decompressed_bytes)) * 100 if decompressed_bytes else 0
            }
        else:
            json_bytes = data.encode('utf-8')
            return {
                'compressed': False,
                'original_size': len(json_bytes),
                'compressed_size': len(json_bytes),
                'compression_ratio': 1.0,
                'savings_percentage': 0.0
            }
            
    except Exception as e:
        logger.warning("获取压缩信息失败", 
                     extra_data={"error": str(e)}, exception=e)
        return {
            'compressed': False,
            'original_size': len(data.encode('utf-8')) if data else 0,
            'compressed_size': len(data.encode('utf-8')) if data else 0,
            'compression_ratio': 1.0,
            'savings_percentage': 0.0
        }