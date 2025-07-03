"""
用户数据模型
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.db.database import Base


class User(Base):
    """用户模型"""
    
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    
    # 用户偏好设置（JSON格式存储）
    preferences = Column(JSONB, default=dict, nullable=False)
    
    # 时间戳 - 使用UTC时间，不带时区信息存储
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系 - 更新以适配新的数据库结构
    base_documents = relationship("BaseDocument", back_populates="user", cascade="all, delete-orphan")
    custom_themes = relationship("CustomTheme", back_populates="user", cascade="all, delete-orphan")
    favorite_documents = relationship("FavoriteDocument", back_populates="user", cascade="all, delete-orphan")
    generated_images = relationship("GeneratedImage", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, email={self.email})>" 