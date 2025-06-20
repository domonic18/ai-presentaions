"""
Repository基础类
定义通用的数据访问接口和方法
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Type, TypeVar, Union
from uuid import UUID

from sqlalchemy import select, or_
from sqlalchemy.sql.functions import count as func_count
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

ModelType = TypeVar("ModelType", bound=DeclarativeBase)


class BaseRepository(ABC):
    """Repository基础类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    @property
    @abstractmethod
    def model(self) -> Type[ModelType]:
        """返回Repository对应的模型类"""
        pass
    
    async def get_by_id(self, id: Union[str, UUID]) -> Optional[ModelType]:
        """根据ID获取单个记录"""
        query = select(self.model).filter(self.model.id == str(id))
        result = await self.db.execute(query)
        return result.scalars().first()
    
    async def create(self, **kwargs) -> ModelType:
        """创建新记录"""
        # 确保UUID字段转换正确
        if 'id' in kwargs and isinstance(kwargs['id'], str):
            import uuid
            kwargs['id'] = uuid.UUID(kwargs['id'])
        if 'user_id' in kwargs and isinstance(kwargs['user_id'], str):
            import uuid  
            kwargs['user_id'] = uuid.UUID(kwargs['user_id'])
        if 'presentation_id' in kwargs and isinstance(kwargs['presentation_id'], str):
            import uuid
            kwargs['presentation_id'] = uuid.UUID(kwargs['presentation_id'])
            
        instance = self.model(**kwargs)
        self.db.add(instance)
        await self.db.commit()
        await self.db.refresh(instance)
        return instance
    
    async def update(self, id: Union[str, UUID], **kwargs) -> Optional[ModelType]:
        """更新记录"""
        instance = await self.get_by_id(id)
        if not instance:
            return None
        
        for key, value in kwargs.items():
            if hasattr(instance, key):
                setattr(instance, key, value)
        
        await self.db.commit()
        await self.db.refresh(instance)
        return instance
    
    async def delete(self, id: Union[str, UUID]) -> bool:
        """删除记录"""
        instance = await self.get_by_id(id)
        if not instance:
            return False
        
        await self.db.delete(instance)
        await self.db.commit()
        return True
    
    async def count(self, **filters) -> int:
        """统计记录数量"""
        query = select(func_count())
        
        for key, value in filters.items():
            if hasattr(self.model, key):
                query = query.filter(getattr(self.model, key) == value)
        
        result = await self.db.execute(query)
        return result.scalar() or 0 