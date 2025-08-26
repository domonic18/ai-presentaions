"""
生成图片数据模型
"""

from datetime import datetime, timezone
from sqlalchemy import Column, ForeignKey, String, Text, Integer, Boolean
from sqlalchemy.dialects.postgresql import TIMESTAMP
from sqlalchemy.orm import relationship

from app.db.database import Base


class GeneratedImage(Base):
    """生成图片模型 - 对应前端GeneratedImage"""
    
    __tablename__ = "generated_images"
    
    id = Column(String(30), primary_key=True, index=True)
    user_id = Column(String(30), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    prompt = Column(Text, nullable=False)
    image_url = Column(Text, nullable=False)  # 原始图片URL
    
    # COS存储相关字段
    prompt_hash = Column(String(64), nullable=True, index=True)  # 提示词哈希值
    cos_key = Column(Text, nullable=True)  # COS对象键
    cos_bucket = Column(String(100), nullable=True)  # COS存储桶名称
    cos_region = Column(String(50), nullable=True)  # COS地域
    
    # 本地存储相关字段（保持向后兼容）
    local_path = Column(Text, nullable=True)  # 本地存储路径
    access_url = Column(Text, nullable=True)  # 本地访问URL
    is_local_stored = Column(Boolean, default=False, nullable=False)  # 是否已本地化存储
    
    # 其他字段
    model_name = Column(String(100), nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    file_size = Column(Integer, nullable=True)  # 文件大小（字节）
    mime_type = Column(String(50), nullable=True)  # MIME类型
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    user = relationship("User", back_populates="generated_images")
    
    def __repr__(self) -> str:
        return f"<GeneratedImage(id={self.id}, model_name={self.model_name})>" 