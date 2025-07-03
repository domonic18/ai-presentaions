"""
幻灯片演示文稿数据模型
完全向前端Prisma模型看齐
"""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from enum import Enum

from sqlalchemy import Boolean, Column, ForeignKey, String, Text, CheckConstraint, ARRAY
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP, ENUM
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship

from app.db.database import Base


class DocumentType(str, Enum):
    """文档类型枚举"""
    NOTE = "NOTE"
    DOCUMENT = "DOCUMENT" 
    DRAWING = "DRAWING"
    DESIGN = "DESIGN"
    STICKY_NOTES = "STICKY_NOTES"
    MIND_MAP = "MIND_MAP"
    RAG = "RAG"
    RESEARCH_PAPER = "RESEARCH_PAPER"
    FLIPBOOK = "FLIPBOOK"
    PRESENTATION = "PRESENTATION"


class BaseDocument(Base):
    """基础文档模型 - 对应前端BaseDocument"""
    
    __tablename__ = "base_documents"
    
    # 使用VARCHAR(30)存储CUID格式的ID，兼容前端
    id = Column(String(30), primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    type = Column(ENUM(DocumentType, name="document_type"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    thumbnail_url = Column(Text, nullable=True)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)
    document_type = Column(String(50), nullable=False)
    
    # 添加检查约束确保type和document_type一致性
    __table_args__ = (
        CheckConstraint(
            "(type::text = upper(document_type)) OR (type::text = document_type)",
            name="check_document_type_consistency"
        ),
    )
    
    # 关联关系
    user = relationship("User", back_populates="base_documents")
    presentation = relationship("Presentation", back_populates="base", uselist=False, cascade="all, delete-orphan")
    favorite_documents = relationship("FavoriteDocument", back_populates="document", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<BaseDocument(id={self.id}, title={self.title}, type={self.type})>"


class CustomTheme(Base):
    """自定义主题模型 - 对应前端CustomTheme"""
    
    __tablename__ = "custom_themes"
    
    id = Column(String(30), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    logo_url = Column(Text, nullable=True)
    is_public = Column(Boolean, default=False, nullable=False)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    theme_data = Column(JSONB, nullable=False)  # 完整的主题配置
    
    # 关联关系
    user = relationship("User", back_populates="custom_themes")
    presentations = relationship("Presentation", back_populates="custom_theme")
    
    def __repr__(self) -> str:
        return f"<CustomTheme(id={self.id}, name={self.name})>"


class Presentation(Base):
    """演示文稿模型 - 对应前端Presentation，向Prisma看齐"""
    
    __tablename__ = "presentations"
    
    # 主键引用base_documents的id，实现1:1关系
    id = Column(String(30), ForeignKey("base_documents.id", ondelete="CASCADE"), primary_key=True)
    content = Column(JSONB, nullable=False)  # 演示文稿内容，包含幻灯片、主题等
    theme = Column(String(100), default="default", nullable=False)  # 主题名称
    image_model = Column(String(100), nullable=True)  # 用于生成图片的模型
    presentation_style = Column(String(100), nullable=True)  # 演示文稿样式
    language = Column(String(10), default="en-US", nullable=True)  # 演示文稿语言
    outline = Column(ARRAY(Text), nullable=True)  # 演示文稿大纲
    template_id = Column(String(30), nullable=True)  # 模板ID
    custom_theme_id = Column(String(30), ForeignKey("custom_themes.id"), nullable=True, index=True)
    
    # 关联关系
    base = relationship("BaseDocument", back_populates="presentation")
    custom_theme = relationship("CustomTheme", back_populates="presentations")
    
    def __repr__(self) -> str:
        return f"<Presentation(id={self.id}, theme={self.theme})>"


class FavoriteDocument(Base):
    """收藏文档模型 - 对应前端FavoriteDocument"""
    
    __tablename__ = "favorite_documents"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(String(30), ForeignKey("base_documents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    document = relationship("BaseDocument", back_populates="favorite_documents")
    user = relationship("User", back_populates="favorite_documents")
    
    def __repr__(self) -> str:
        return f"<FavoriteDocument(id={self.id}, document_id={self.document_id}, user_id={self.user_id})>"


class GeneratedImage(Base):
    """生成图片模型 - 对应前端GeneratedImage"""
    
    __tablename__ = "generated_images"
    
    id = Column(String(30), primary_key=True, index=True)
    url = Column(Text, nullable=False)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt = Column(Text, nullable=False)
    
    # 关联关系
    user = relationship("User", back_populates="generated_images")
    
    def __repr__(self) -> str:
        return f"<GeneratedImage(id={self.id}, url={self.url})>" 