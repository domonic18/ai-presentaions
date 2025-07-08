"""
图片存储服务
管理图片的下载、存储和访问，解决外部图片URL过期问题
"""
import os
import uuid
import hashlib
import aiohttp
import aiofiles
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from urllib.parse import urlparse, unquote
import mimetypes
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# 全局服务实例
image_storage_service = ImageStorageService()


class ImageStorageService:
    """图片存储服务 - 管理图片的下载、存储和访问"""
    
    def __init__(self):
        # 本地图片存储目录
        self.storage_dir = Path(settings.workspace_dir) / "images"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        # 临时下载目录
        self.temp_dir = self.storage_dir / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        # 支持的图片格式
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        
        # 最大文件大小 (10MB)
        self.max_file_size = 10 * 1024 * 1024
        
        self.logger = logger
    
    async def download_and_store_image(
        self, 
        image_url: str, 
        presentation_id: str,
        slide_id: Optional[str] = None,
        image_type: str = "generated"
    ) -> Optional[Dict[str, Any]]:
        """
        下载并存储图片到本地
        
        Args:
            image_url: 原始图片URL
            presentation_id: 演示文稿ID
            slide_id: 幻灯片ID（可选）
            image_type: 图片类型 (generated/uploaded/root)
            
        Returns:
            Dict包含本地路径、URL等信息，失败返回None
        """
        try:
            self.logger.info(
                "开始下载图片",
                extra_data={
                    "image_url": image_url[:100] + "..." if len(image_url) > 100 else image_url,
                    "presentation_id": presentation_id,
                    "slide_id": slide_id,
                    "image_type": image_type
                }
            )
            
            # 解析原始URL
            parsed_url = urlparse(image_url)
            if not parsed_url.scheme:
                raise ValueError(f"无效的图片URL: {image_url}")
            
            # 生成唯一文件名
            file_info = await self._generate_unique_filename(
                image_url, presentation_id, slide_id, image_type
            )
            
            if not file_info:
                return None
            
            # 下载图片
            local_path = await self._download_image(image_url, file_info['local_path'])
            if not local_path:
                return None
            
            # 验证图片文件
            if not await self._validate_image_file(local_path):
                await self._cleanup_file(local_path)
                return None
            
            # 生成访问URL
            access_url = await self._generate_access_url(local_path)
            
            result = {
                "original_url": image_url,
                "local_path": str(local_path),
                "access_url": access_url,
                "filename": file_info['filename'],
                "file_size": local_path.stat().st_size,
                "mime_type": file_info['mime_type'],
                "created_at": datetime.utcnow().isoformat(),
                "presentation_id": presentation_id,
                "slide_id": slide_id,
                "image_type": image_type
            }
            
            self.logger.info(
                "图片下载存储成功",
                extra_data={
                    "local_path": str(local_path),
                    "file_size": result["file_size"],
                    "presentation_id": presentation_id
                }
            )
            
            return result
            
        except Exception as e:
            self.logger.error(
                "图片下载存储失败",
                extra_data={
                    "image_url": image_url[:100] + "..." if len(image_url) > 100 else image_url,
                    "presentation_id": presentation_id,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                exception=e
            )
            return None
    
    async def _generate_unique_filename(
        self, 
        image_url: str, 
        presentation_id: str,
        slide_id: Optional[str], 
        image_type: str
    ) -> Optional[Dict[str, Any]]:
        """生成唯一的文件名"""
        try:
            # 从URL提取原始文件名和扩展名
            parsed_url = urlparse(image_url)
            path = unquote(parsed_url.path)
            original_name = Path(path).name
            
            # 获取文件扩展名
            if '.' in original_name:
                ext = '.' + original_name.split('.')[-1].lower()
            else:
                ext = '.jpg'  # 默认扩展名
            
            # 验证扩展名
            if ext not in self.supported_formats:
                ext = '.jpg'
            
            # 生成唯一ID
            url_hash = hashlib.md5(image_url.encode('utf-8')).hexdigest()[:8]
            unique_id = f"{presentation_id}_{slide_id or 'common'}_{url_hash}"
            
            # 构建文件名
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"{image_type}_{unique_id}_{timestamp}{ext}"
            
            # 构建存储路径
            date_dir = self.storage_dir / datetime.utcnow().strftime("%Y%m%d")
            date_dir.mkdir(parents=True, exist_ok=True)
            
            local_path = date_dir / filename
            
            # 获取MIME类型
            mime_type = mimetypes.guess_type(filename)[0] or 'image/jpeg'
            
            return {
                "filename": filename,
                "local_path": local_path,
                "mime_type": mime_type,
                "unique_id": unique_id
            }
            
        except Exception as e:
            self.logger.error(f"生成文件名失败: {e}")
            return None
    
    async def _download_image(self, image_url: str, local_path: Path) -> Optional[Path]:
        """下载图片到本地路径"""
        try:
            timeout = aiohttp.ClientTimeout(total=30)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(image_url) as response:
                    if response.status != 200:
                        self.logger.warning(f"图片下载失败，HTTP状态码: {response.status}")
                        return None
                    
                    # 检查内容长度
                    content_length = response.headers.get('content-length')
                    if content_length and int(content_length) > self.max_file_size:
                        self.logger.warning(f"图片文件过大: {content_length} bytes")
                        return None
                    
                    # 检查内容类型
                    content_type = response.headers.get('content-type', '')
                    if not content_type.startswith('image/'):
                        self.logger.warning(f"不是图片文件，内容类型: {content_type}")
                        return None
                    
                    # 下载并保存文件
                    downloaded_size = 0
                    async with aiofiles.open(local_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            downloaded_size += len(chunk)
                            if downloaded_size > self.max_file_size:
                                raise ValueError("文件大小超过限制")
                            await f.write(chunk)
                    
                    return local_path
                    
        except Exception as e:
            self.logger.error(f"下载图片失败: {e}")
            await self._cleanup_file(local_path)
            return None
    
    async def _validate_image_file(self, local_path: Path) -> bool:
        """验证图片文件有效性"""
        try:
            if not local_path.exists():
                return False
            
            # 检查文件大小
            file_size = local_path.stat().st_size
            if file_size == 0 or file_size > self.max_file_size:
                return False
            
            # 简单的图片格式验证（检查文件头）
            async with aiofiles.open(local_path, 'rb') as f:
                header = await f.read(12)
                
                # 检查常见图片格式的文件头
                if header.startswith(b'\xff\xd8\xff'):  # JPEG
                    return True
                elif header.startswith(b'\x89PNG\r\n\x1a\n'):  # PNG
                    return True
                elif header.startswith(b'GIF87a') or header.startswith(b'GIF89a'):  # GIF
                    return True
                elif header.startswith(b'RIFF') and b'WEBP' in header:  # WebP
                    return True
                elif header.startswith(b'BM'):  # BMP
                    return True
                else:
                    self.logger.warning(f"未知的图片格式: {local_path}")
                    return False
                    
        except Exception as e:
            self.logger.error(f"验证图片文件失败: {e}")
            return False
    
    async def _generate_access_url(self, local_path: Path) -> str:
        """生成本地图片的访问URL"""
        try:
            # 获取相对于storage_dir的路径
            relative_path = local_path.relative_to(self.storage_dir)
            
            # 构建API访问URL
            api_path = f"/api/v1/images/{relative_path}"
            
            return api_path
            
        except Exception as e:
            self.logger.error(f"生成访问URL失败: {e}")
            return ""
    
    async def _cleanup_file(self, file_path: Path):
        """清理文件"""
        try:
            if file_path.exists():
                file_path.unlink()
        except Exception as e:
            self.logger.error(f"清理文件失败: {e}")
    
    def get_local_path_by_url(self, access_url: str) -> Optional[Path]:
        """根据访问URL获取本地路径"""
        try:
            if access_url.startswith("/api/v1/images/"):
                relative_path = access_url.replace("/api/v1/images/", "")
                local_path = self.storage_dir / relative_path
                
                if local_path.exists():
                    return local_path
                    
        except Exception as e:
            self.logger.error(f"获取本地路径失败: {e}")
        
        return None
    
    async def cleanup_old_images(self, days_to_keep: int = 30):
        """清理过期的图片文件"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days_to_keep)
            cleaned_count = 0
            
            for date_dir in self.storage_dir.iterdir():
                if date_dir.is_dir() and date_dir.name.isdigit():
                    try:
                        dir_date = datetime.strptime(date_dir.name, "%Y%m%d")
                        if dir_date < cutoff_date:
                            # 删除整个日期目录
                            for file_path in date_dir.rglob("*"):
                                if file_path.is_file():
                                    file_path.unlink()
                                    cleaned_count += 1
                            date_dir.rmdir()
                    except ValueError:
                        continue
            
            self.logger.info(f"清理完成，删除了 {cleaned_count} 个过期图片文件")
            
        except Exception as e:
            self.logger.error(f"清理过期图片失败: {e}")
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """获取存储统计信息"""
        try:
            total_files = 0
            total_size = 0
            
            for file_path in self.storage_dir.rglob("*"):
                if file_path.is_file():
                    total_files += 1
                    total_size += file_path.stat().st_size
            
            return {
                "total_files": total_files,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "storage_dir": str(self.storage_dir)
            }
            
        except Exception as e:
            self.logger.error(f"获取存储统计失败: {e}")
            return {}


# 全局实例
image_storage_service = ImageStorageService() 