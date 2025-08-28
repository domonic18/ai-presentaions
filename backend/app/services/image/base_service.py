"""
图片服务基础类
定义统一的图片管理接口
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.image import Image
# 暂时注释掉schema导入，等第二阶段实现
# from app.schemas.image import ImageCreate, ImageUpdate, ImageFilters, ImageResponse
from typing import Any


class BaseImageService(ABC):
    """图片服务基类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    @abstractmethod
    async def create_image(self, create_data: Any, user_id: str) -> Image:
        """
        创建图片记录
        
        Args:
            create_data: 图片创建数据
            user_id: 用户ID
            
        Returns:
            Image: 创建的图片记录
            
        Raises:
            ImageServiceError: 创建失败时抛出
        """
        pass
    
    @abstractmethod
    async def get_image(self, image_id: str, user_id: str) -> Optional[Image]:
        """
        获取图片详情
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            
        Returns:
            Optional[Image]: 图片记录，不存在时返回None
            
        Raises:
            ImageServiceError: 获取失败时抛出
        """
        pass
    
    @abstractmethod
    async def list_images(
        self, 
        user_id: str, 
        filters: Optional[Any] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Image]:
        """
        获取图片列表
        
        Args:
            user_id: 用户ID
            filters: 过滤条件
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[Image]: 图片列表
            
        Raises:
            ImageServiceError: 获取失败时抛出
        """
        pass
    
    @abstractmethod
    async def update_image(
        self, 
        image_id: str, 
        user_id: str, 
        update_data: Any
    ) -> Optional[Image]:
        """
        更新图片信息
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            update_data: 更新数据
            
        Returns:
            Optional[Image]: 更新后的图片记录
            
        Raises:
            ImageServiceError: 更新失败时抛出
        """
        pass
    
    @abstractmethod
    async def delete_image(self, image_id: str, user_id: str) -> bool:
        """
        删除图片
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
            
        Raises:
            ImageServiceError: 删除失败时抛出
        """
        pass
    
    @abstractmethod
    async def get_image_url(
        self, 
        image_id: str, 
        user_id: str, 
        expires: int = 3600
    ) -> Optional[str]:
        """
        获取图片访问URL
        
        Args:
            image_id: 图片ID
            user_id: 用户ID
            expires: URL过期时间（秒）
            
        Returns:
            Optional[str]: 访问URL，图片不存在时返回None
            
        Raises:
            ImageServiceError: 获取URL失败时抛出
        """
        pass
    
    @abstractmethod
    async def count_images(
        self, 
        user_id: str, 
        filters: Optional[Any] = None
    ) -> int:
        """
        统计图片数量
        
        Args:
            user_id: 用户ID
            filters: 过滤条件
            
        Returns:
            int: 图片数量
            
        Raises:
            ImageServiceError: 统计失败时抛出
        """
        pass


class ImageServiceError(Exception):
    """图片服务异常"""
    
    def __init__(
        self, 
        message: str, 
        code: Optional[str] = None, 
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}
        
    def __str__(self) -> str:
        if self.code:
            return f"[{self.code}] {self.message}"
        return self.message