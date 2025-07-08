"""
图片存储服务
专注于图片文件的下载、存储和管理
"""
import os
import uuid
import hashlib
import aiohttp
import aiofiles
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlparse, unquote
import mimetypes
from datetime import datetime, timedelta

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageStorageService:
    """图片存储服务 - 管理图片的下载、存储和访问"""
    
    def __init__(self):
        self.storage_dir = Path(settings.workspace_dir) / "images"
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.temp_dir = self.storage_dir / "temp"
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        self.max_file_size = 10 * 1024 * 1024
        self.logger = logger
    
    async def download_and_store_image(
        self,
        image_url: str,
        presentation_id: str,
        slide_id: Optional[str] = None,
        image_type: str = "content"
    ) -> Dict[str, Any]:
        """
        下载并存储图片到本地
        
        Args:
            image_url: 图片URL
            presentation_id: 演示文稿ID
            slide_id: 幻灯片ID（可选）
            image_type: 图片类型（root_image, content, generated等）
            
        Returns:
            包含存储结果的字典
        """
        try:
            # 生成唯一的本地文件名
            local_filename = self._generate_filename(
                image_url, presentation_id, slide_id, image_type
            )
            
            # 创建日期目录
            date_dir = self._create_date_directory()
            local_path = date_dir / local_filename
            
            # 下载图片
            download_success = await self._download_image(image_url, local_path)
            if not download_success:
                return self._create_error_result("下载图片失败")
            
            # 验证图片文件
            if not await self._validate_image_file(local_path):
                await self._cleanup_file(local_path)
                return self._create_error_result("图片文件验证失败")
            
            # 生成访问URL
            access_url = await self._generate_access_url(local_path)
            
            # 返回成功结果
            return self._create_success_result(
                image_url, local_path, access_url, presentation_id, slide_id, image_type
            )
            
        except Exception as e:
            self.logger.error(f"存储图片失败: {e}")
            return self._create_error_result(f"存储过程中出错: {str(e)}")
    
    def _generate_filename(
        self, 
        image_url: str, 
        presentation_id: str, 
        slide_id: Optional[str], 
        image_type: str
    ) -> str:
        """生成本地文件名"""
        # 提取文件扩展名
        parsed_url = urlparse(image_url)
        original_ext = Path(unquote(parsed_url.path)).suffix.lower()
        
        if original_ext not in self.supported_formats:
            original_ext = '.jpg'  # 默认扩展名
        
        # 生成唯一标识符
        url_hash = hashlib.md5(image_url.encode()).hexdigest()[:8]
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        
        # 构建文件名
        parts = [image_type, presentation_id]
        if slide_id:
            parts.append(slide_id)
        parts.extend([url_hash, timestamp])
        
        filename = "_".join(parts) + original_ext
        return filename
    
    def _create_date_directory(self) -> Path:
        """创建日期目录"""
        date_str = datetime.utcnow().strftime("%Y%m%d")
        date_dir = self.storage_dir / date_str
        date_dir.mkdir(exist_ok=True)
        return date_dir
    
    async def _download_image(self, image_url: str, local_path: Path) -> bool:
        """下载图片到本地"""
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=30)) as session:
                async with session.get(image_url) as response:
                    response.raise_for_status()
                    
                    # 检查内容类型
                    content_type = response.headers.get('content-type', '')
                    if not content_type.startswith('image/'):
                        self.logger.warning(f"非图片内容类型: {content_type}")
                        return False
                    
                    # 检查文件大小
                    content_length = response.headers.get('content-length')
                    if content_length and int(content_length) > self.max_file_size:
                        self.logger.warning(f"文件过大: {content_length} bytes")
                        return False
                    
                    # 写入文件
                    async with aiofiles.open(local_path, 'wb') as f:
                        async for chunk in response.content.iter_chunked(8192):
                            await f.write(chunk)
                    
                    self.logger.info(f"图片下载成功: {local_path}")
                    return True
                    
        except Exception as e:
            self.logger.error(f"下载图片失败: {e}")
            return False
    
    async def _validate_image_file(self, local_path: Path) -> bool:
        """验证图片文件有效性"""
        try:
            if not local_path.exists():
                return False
            
            file_size = local_path.stat().st_size
            if file_size == 0 or file_size > self.max_file_size:
                return False
            
            # 检查文件头
            async with aiofiles.open(local_path, 'rb') as f:
                header = await f.read(12)
                
                if (header.startswith(b'\xff\xd8\xff') or  # JPEG
                    header.startswith(b'\x89PNG\r\n\x1a\n') or  # PNG
                    header.startswith(b'GIF87a') or header.startswith(b'GIF89a') or  # GIF
                    header.startswith(b'RIFF') and b'WEBP' in header or  # WebP
                    header.startswith(b'BM')):  # BMP
                    return True
                
                self.logger.warning(f"未知的图片格式: {local_path}")
                return False
                
        except Exception as e:
            self.logger.error(f"验证图片文件失败: {e}")
            return False
    
    async def _generate_access_url(self, local_path: Path) -> str:
        """生成本地图片的访问URL"""
        try:
            relative_path = local_path.relative_to(self.storage_dir)
            return f"/api/v1/images/{relative_path}"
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
    
    def _create_success_result(
        self, 
        original_url: str, 
        local_path: Path, 
        access_url: str,
        presentation_id: str,
        slide_id: Optional[str],
        image_type: str
    ) -> Dict[str, Any]:
        """创建成功结果"""
        return {
            "original_url": original_url,
            "local_path": str(local_path),
            "access_url": access_url,
            "filename": local_path.name,
            "file_size": local_path.stat().st_size,
            "mime_type": mimetypes.guess_type(str(local_path))[0] or "image/jpeg",
            "created_at": datetime.utcnow().isoformat(),
            "presentation_id": presentation_id,
            "slide_id": slide_id,
            "image_type": image_type
        }
    
    def _create_error_result(self, error_message: str) -> Dict[str, Any]:
        """创建错误结果"""
        return {
            "error": error_message,
            "timestamp": datetime.utcnow().isoformat()
        }
    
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