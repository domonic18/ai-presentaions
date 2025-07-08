"""
PPTX图片处理器
专门处理PPTX导出中的图片相关逻辑
"""
import os
import tempfile
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

from app.core.config import settings
from app.core.logging import get_logger
from app.services.image import image_storage_service

logger = get_logger(__name__)


class ImageHandler:
    """PPTX图片处理器"""
    
    def __init__(self):
        self.logger = logger
    
    def resolve_image_path(self, image_url: str) -> Optional[str]:
        """
        解析图片路径，支持本地图片和远程图片
        
        Args:
            image_url: 图片URL，可能是本地API路径或远程URL
            
        Returns:
            str: 实际的本地文件路径，如果无法解析返回None
        """
        try:
            if not image_url:
                return None
            
            # 1. 检查是否是本地API路径
            if image_url.startswith('/api/v1/images/'):
                return self._resolve_local_api_path(image_url)
            
            # 2. 检查是否是绝对本地路径
            if os.path.isabs(image_url) and os.path.exists(image_url):
                self.logger.debug(f"使用绝对路径图片: {image_url}")
                return image_url
            
            # 3. 检查是否是相对路径
            if not image_url.startswith(('http://', 'https://')):
                return self._resolve_relative_path(image_url)
            
            # 4. 处理远程URL
            if image_url.startswith(('http://', 'https://')):
                return self._download_temp_image(image_url)
            
            self.logger.warning(f"无法解析图片路径: {image_url}")
            return None
            
        except Exception as e:
            self.logger.error(f"解析图片路径失败: {e}")
            return None
    
    def _resolve_local_api_path(self, image_url: str) -> Optional[str]:
        """解析本地API路径"""
        local_path = image_storage_service.get_local_path_by_url(image_url)
        if local_path and local_path.exists():
            self.logger.debug(f"使用本地存储图片: {local_path}")
            return str(local_path)
        return None
    
    def _resolve_relative_path(self, image_url: str) -> Optional[str]:
        """解析相对路径"""
        workspace_path = Path(settings.workspace_dir) / image_url
        if workspace_path.exists():
            self.logger.debug(f"使用相对路径图片: {workspace_path}")
            return str(workspace_path)
        return None
    
    def _download_temp_image(self, image_url: str) -> Optional[str]:
        """
        临时下载远程图片到本地
        
        Args:
            image_url: 远程图片URL
            
        Returns:
            str: 临时文件路径，失败返回None
        """
        try:
            import httpx
            
            # 解析URL获取文件扩展名
            ext = self._get_file_extension(image_url)
            
            # 创建临时文件
            temp_file_path = self._create_temp_file(ext)
            
            # 下载图片
            if self._download_image_content(image_url, temp_file_path):
                self.logger.info(f"临时下载图片成功: {temp_file_path}")
                return temp_file_path
            
            return None
                
        except Exception as e:
            self.logger.error(f"临时下载图片失败: {e}")
            return None
    
    def _get_file_extension(self, image_url: str) -> str:
        """获取文件扩展名"""
        parsed_url = urlparse(image_url)
        ext = '.jpg'  # 默认扩展名
        if parsed_url.path:
            path_ext = os.path.splitext(parsed_url.path)[1]
            if path_ext.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
                ext = path_ext.lower()
        return ext
    
    def _create_temp_file(self, ext: str) -> str:
        """创建临时文件"""
        temp_dir = Path(settings.workspace_dir) / "temp_images"
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        temp_file = tempfile.NamedTemporaryFile(
            delete=False, 
            suffix=ext, 
            dir=temp_dir
        )
        temp_file.close()
        return temp_file.name
    
    def _download_image_content(self, image_url: str, temp_file_path: str) -> bool:
        """下载图片内容"""
        try:
            import httpx
            
            with httpx.Client(timeout=30.0) as client:
                response = client.get(image_url)
                response.raise_for_status()
                
                # 检查内容类型
                content_type = response.headers.get('content-type', '')
                if not content_type.startswith('image/'):
                    self.logger.warning(f"不是图片类型: {content_type}")
                    os.unlink(temp_file_path)
                    return False
                
                # 写入文件
                with open(temp_file_path, 'wb') as f:
                    f.write(response.content)
                
                self.logger.debug(f"下载图片成功: {len(response.content)} bytes")
                return True
                
        except Exception as e:
            self.logger.error(f"下载图片内容失败: {e}")
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
            return False 