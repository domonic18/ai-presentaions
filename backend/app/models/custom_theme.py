"""
自定义主题数据模型
"""

from datetime import datetime, timezone
from typing import Dict, Any
from sqlalchemy import Boolean, Column, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP, JSONB
from sqlalchemy.orm import relationship

from app.db.database import Base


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