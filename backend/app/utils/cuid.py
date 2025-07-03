"""
CUID生成工具
兼容前端Prisma使用的CUID格式
"""

import random
import string
import time
from hashlib import sha256


def generate_cuid() -> str:
    """
    生成CUID格式的ID
    
    CUID格式：c + timestamp + counter + fingerprint + random
    为了简化，我们生成一个与前端兼容的格式
    
    Returns:
        str: CUID格式的字符串
    """
    # 时间戳部分（6位）
    timestamp = str(int(time.time() * 1000))[-6:]
    
    # 计数器部分（2位）
    counter = ''.join(random.choices(string.digits + string.ascii_lowercase, k=2))
    
    # 随机部分（16位）
    random_part = ''.join(random.choices(string.digits + string.ascii_lowercase, k=16))
    
    # 生成类似CUID的格式
    cuid = f"c{timestamp}{counter}{random_part}"
    
    return cuid


def is_valid_cuid(cuid: str) -> bool:
    """
    验证CUID格式是否有效
    
    Args:
        cuid: 要验证的CUID字符串
        
    Returns:
        bool: 是否为有效的CUID格式
    """
    if not isinstance(cuid, str):
        return False
    
    # CUID通常是25个字符
    if len(cuid) < 20 or len(cuid) > 30:
        return False
    
    # 应该以'c'开头
    if not cuid.startswith('c'):
        return False
    
    # 其余部分应该是字母数字
    return cuid[1:].isalnum()


def generate_presentation_id() -> str:
    """生成演示文稿专用的ID"""
    return generate_cuid()


def generate_theme_id() -> str:
    """生成主题专用的ID"""
    return generate_cuid()


def generate_image_id() -> str:
    """生成图片专用的ID"""
    return generate_cuid() 