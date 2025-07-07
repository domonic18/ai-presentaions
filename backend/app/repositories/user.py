"""
用户Repository
负责用户的数据访问逻辑
"""

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    """用户Repository"""
    
    @property
    def model(self) -> type[User]:
        return User
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        query = select(User).filter(User.email == email)
        result = await self.db.execute(query)
        return result.scalars().first()
        
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        return await super().get_by_id(user_id) 