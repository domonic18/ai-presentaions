"""
生成图片数据模型
"""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, ForeignKey, String, Text, Integer
from sqlalchemy.dialects.postgresql import UUID, TIMESTAMP
from sqlalchemy.orm import relationship

from app.db.database import Base


class GeneratedImage(Base):
    """生成图片模型 - 对应前端GeneratedImage"""
    
    __tablename__ = "generated_images"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt = Column(Text, nullable=False)
    image_url = Column(Text, nullable=False)
    model_name = Column(String(100), nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    user = relationship("User", back_populates="generated_images")
    
    def __repr__(self) -> str:
        return f"<GeneratedImage(id={self.id}, model_name={self.model_name})>" 