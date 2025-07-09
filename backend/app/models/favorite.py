"""
收藏文档数据模型
"""

from datetime import datetime, timezone
from sqlalchemy import Column, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from sqlalchemy.orm import relationship

from app.db.database import Base


class FavoriteDocument(Base):
    """收藏文档模型 - 对应前端FavoriteDocument"""
    
    __tablename__ = "favorite_documents"
    
    id = Column(String(36), primary_key=True, index=True)  # 使用UUID格式以匹配前端
    document_id = Column(String(30), ForeignKey("base_documents.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(String(30), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    document = relationship("BaseDocument", back_populates="favorite_documents")
    user = relationship("User", back_populates="favorite_documents")
    
    def __repr__(self) -> str:
        return f"<FavoriteDocument(id={self.id}, document_id={self.document_id}, user_id={self.user_id})>" 