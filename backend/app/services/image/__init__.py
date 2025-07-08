"""
图片服务模块
统一管理图片生成、存储和文件访问等功能
"""

from .service import GeneratedImageService
from .storage import ImageStorageService
from .file_handler import ImageFileHandler

# 创建全局实例
image_storage_service = ImageStorageService()

__all__ = [
    "GeneratedImageService",
    "ImageStorageService", 
    "ImageFileHandler",
    "image_storage_service"
] 