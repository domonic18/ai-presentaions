"""
AI 模型配置表
"""

from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, Float

from app.db.database import Base


class AIModel(Base):
    __tablename__ = "ai_models"

    id = Column(String(64), primary_key=True)
    # text | image | embedding
    model_type = Column(String(16), nullable=False, index=True)
    name = Column(String(128), nullable=False, unique=True, index=True)
    provider = Column(String(64), nullable=False, default="openai")
    base_url = Column(String(256), nullable=False)

    # 加密后的 API Key（密文）。后端不直接返回明文
    encrypted_api_key = Column(Text, nullable=True)

    # 参数
    temperature = Column(Float, nullable=True)
    max_tokens = Column(Integer, nullable=True)
    quality = Column(String(32), nullable=True)
    size = Column(String(32), nullable=True)

    description = Column(Text, nullable=True)
    enabled = Column(Boolean, default=True, nullable=False)
    is_default = Column(Boolean, default=False, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


