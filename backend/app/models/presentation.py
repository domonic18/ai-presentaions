"""
幻灯片演示文稿数据模型
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.db.database import Base


class Presentation(Base):
    """幻灯片演示文稿模型"""
    
    __tablename__ = "presentations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # 主题设置
    theme_id = Column(String(100), nullable=True)
    theme_settings = Column(JSONB, default=dict, nullable=False)
    
    # 状态管理
    is_public = Column(Boolean, default=False, nullable=False)
    is_template = Column(Boolean, default=False, nullable=False)
    
    # 所有者关联
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    # 时间戳 - 使用UTC时间，不带时区信息存储
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    user = relationship("User", back_populates="presentations")
    slides = relationship("Slide", back_populates="presentation", cascade="all, delete-orphan", order_by="Slide.slide_index")
    
    def __repr__(self) -> str:
        return f"<Presentation(id={self.id}, title={self.title})>"


class Slide(Base):
    """幻灯片页面模型"""
    
    __tablename__ = "slides"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    slide_index = Column(Integer, nullable=False, index=True)
    layout_type = Column(Integer, nullable=False, default=1)
    
    # 幻灯片内容（JSON格式存储，兼容Tiptap格式）
    content = Column(JSONB, default=dict, nullable=False)
    
    # 样式设置（JSON格式存储）
    styles = Column(JSONB, default=dict, nullable=False)
    
    # 演示文稿关联
    presentation_id = Column(UUID(as_uuid=True), ForeignKey("presentations.id"), nullable=False, index=True)
    
    # 时间戳 - 使用UTC时间，不带时区信息存储
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    presentation = relationship("Presentation", back_populates="slides")
    
    def __repr__(self) -> str:
        return f"<Slide(id={self.id}, index={self.slide_index}, presentation_id={self.presentation_id})>" 