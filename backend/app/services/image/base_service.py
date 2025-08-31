"""
基础图片服务抽象类
提供图片服务共有的基础功能和方法
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.image import ImageRepository
from app.services.image.storage.cos_storage import COSStorage


class BaseImageService(ABC):
    """基础图片服务抽象类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ImageRepository(db)
        self.cos_storage = COSStorage()
    
    @abstractmethod
    async def execute_core_operation(self, *args, **kwargs) -> Dict[str, Any]:
        """执行核心业务操作 - 由子类实现"""
        pass
    
    async def _process_search_result(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """处理搜索结果，生成前端需要的格式"""
        image = result["image"]
        
        # 生成访问URL
        access_url = ""
        if image.cos_key:
            access_url = await self.cos_storage.generate_url(image.cos_key)
        
        return {
            "id": image.id,
            "url": access_url,
            "cos_key": image.cos_key,
            "prompt": image.prompt,
            "model_name": image.model_name,
            "width": image.width,
            "height": image.height,
            "file_size": image.file_size,
            "mime_type": image.mime_type,
            "created_at": image.created_at.isoformat() if image.created_at else None,
            "score": result.get("score", 0),
            "match_type": result.get("match_type", "unknown"),
            "confidence": result.get("confidence", 0.0),
            "storage_type": "cos" if image.cos_key else "local",
            "is_cos_stored": bool(image.cos_key)
        }
    
    async def _get_image_by_id(self, image_id: str) -> Any:
        """获取图片信息"""
        return await self.repository.get_image_by_id(image_id)
    
    async def _generate_cos_url(self, cos_key: str, expires: int = 3600) -> str:
        """生成COS访问URL"""
        return await self.cos_storage.generate_url(cos_key, expires)