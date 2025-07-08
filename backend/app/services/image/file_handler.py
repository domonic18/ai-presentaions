"""
图片文件处理器
专门处理图片文件的访问、验证和安全检查
"""
import os
from pathlib import Path
from typing import Optional, Tuple
from fastapi import HTTPException, status
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.logging import get_logger
from app.models.user import User

logger = get_logger(__name__)


class ImageFileHandler:
    """图片文件处理器"""
    
    def __init__(self):
        self.storage_dir = Path(settings.workspace_dir) / "images"
        self.logger = logger
    
    def validate_file_path(self, file_path: str) -> Optional[Path]:
        """
        验证文件路径的安全性
        
        Args:
            file_path: 相对文件路径
            
        Returns:
            验证通过的绝对路径，或None
        """
        try:
            # 解码URL编码的路径
            from urllib.parse import unquote
            decoded_path = unquote(file_path)
            
            # 构建完整路径
            full_path = self.storage_dir / decoded_path
            
            # 安全检查：确保路径在允许的目录内
            try:
                full_path.resolve().relative_to(self.storage_dir.resolve())
            except ValueError:
                self.logger.warning(f"路径遍历攻击尝试: {file_path}")
                return None
            
            # 检查文件是否存在
            if not full_path.exists() or not full_path.is_file():
                self.logger.warning(f"文件不存在: {full_path}")
                return None
            
            return full_path
            
        except Exception as e:
            self.logger.error(f"验证文件路径失败: {e}")
            return None
    
    def create_file_response(
        self, 
        file_path: Path, 
        current_user: User
    ) -> FileResponse:
        """
        创建文件响应
        
        Args:
            file_path: 文件路径
            current_user: 当前用户
            
        Returns:
            FileResponse对象
        """
        try:
            # 验证用户权限（这里可以添加更复杂的权限检查）
            if not current_user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="用户账户未激活"
                )
            
            # 获取MIME类型
            import mimetypes
            media_type, _ = mimetypes.guess_type(str(file_path))
            
            if not media_type or not media_type.startswith('image/'):
                media_type = 'image/jpeg'  # 默认为JPEG
            
            # 创建响应
            response = FileResponse(
                path=str(file_path),
                media_type=media_type,
                filename=file_path.name
            )
            
            # 添加缓存控制头
            response.headers["Cache-Control"] = "public, max-age=3600"  # 1小时缓存
            response.headers["X-Content-Type-Options"] = "nosniff"
            
            self.logger.debug(
                f"提供图片文件服务",
                extra_data={
                    "file_path": str(file_path),
                    "user_id": current_user.id,
                    "media_type": media_type
                }
            )
            
            return response
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"创建文件响应失败: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="文件服务内部错误"
            )
    
    def check_file_access_permission(
        self, 
        file_path: Path, 
        current_user: User
    ) -> bool:
        """
        检查用户是否有访问文件的权限
        
        Args:
            file_path: 文件路径
            current_user: 当前用户
            
        Returns:
            是否有权限访问
        """
        try:
            # 基础权限检查
            if not current_user.is_active:
                return False
            
            # 这里可以添加更复杂的权限逻辑，比如：
            # 1. 检查文件是否属于该用户
            # 2. 检查用户角色权限
            # 3. 检查文件访问白名单等
            
            # 当前简化实现：所有活跃用户都可以访问图片
            return True
            
        except Exception as e:
            self.logger.error(f"检查文件访问权限失败: {e}")
            return False
    
    def get_file_info(self, file_path: Path) -> dict:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            stat = file_path.stat()
            
            import mimetypes
            media_type, _ = mimetypes.guess_type(str(file_path))
            
            return {
                "name": file_path.name,
                "size": stat.st_size,
                "size_mb": round(stat.st_size / (1024 * 1024), 2),
                "media_type": media_type,
                "created_at": stat.st_ctime,
                "modified_at": stat.st_mtime,
                "path": str(file_path.relative_to(self.storage_dir))
            }
            
        except Exception as e:
            self.logger.error(f"获取文件信息失败: {e}")
            return {}
    
    def validate_image_format(self, file_path: Path) -> bool:
        """
        验证图片格式
        
        Args:
            file_path: 文件路径
            
        Returns:
            是否为有效的图片格式
        """
        try:
            # 检查文件扩展名
            ext = file_path.suffix.lower()
            supported_formats = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
            
            if ext not in supported_formats:
                return False
            
            # 检查文件头（魔数）
            with open(file_path, 'rb') as f:
                header = f.read(12)
                
                # 检查常见图片格式的文件头
                if (header.startswith(b'\xff\xd8\xff') or  # JPEG
                    header.startswith(b'\x89PNG\r\n\x1a\n') or  # PNG
                    header.startswith(b'GIF87a') or header.startswith(b'GIF89a') or  # GIF
                    header.startswith(b'RIFF') and b'WEBP' in header or  # WebP
                    header.startswith(b'BM')):  # BMP
                    return True
                
                return False
                
        except Exception as e:
            self.logger.error(f"验证图片格式失败: {e}")
            return False 