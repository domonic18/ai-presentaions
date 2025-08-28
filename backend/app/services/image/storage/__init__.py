"""
图片存储模块
提供统一的存储抽象接口
"""

from .base_storage import BaseStorage, UploadResult, DownloadResult, StorageError
from .cos_storage import COSStorage

__all__ = [
    "BaseStorage",
    "UploadResult", 
    "DownloadResult",
    "StorageError",
    "COSStorage",
]