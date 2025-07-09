"""
演示文稿数据模型
"""

from datetime import datetime, timezone
from sqlalchemy import Column, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, ARRAY, TIMESTAMP
from sqlalchemy.orm import relationship

from app.db.database import Base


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
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), onupdate=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    
    # 关联关系
    base = relationship("BaseDocument", back_populates="presentation")
    custom_theme = relationship("CustomTheme", back_populates="presentations")
    
    def __repr__(self) -> str:
        return f"<Presentation(id={self.id}, theme={self.theme})>" 