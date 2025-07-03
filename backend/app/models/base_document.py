"""
基础文档数据模型
"""

from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import Boolean, Column, ForeignKey, String, Text, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP, ENUM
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