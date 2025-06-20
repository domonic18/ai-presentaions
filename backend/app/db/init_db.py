"""
数据库初始化模块
"""

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import SessionLocal, sync_engine
from app.models.user import User
from app.models.presentation import Presentation, Slide


def init_db() -> None:
    """初始化数据库"""
    # 导入所有模型，确保它们在创建表时被注册
    from app.models import user, presentation
    
    # 创建所有表
    from app.db.database import Base
    Base.metadata.create_all(bind=sync_engine)


def create_initial_data() -> None:
    """创建初始数据"""
    db = SessionLocal()
    try:
        # 这里可以添加初始数据创建逻辑
        # 例如：创建默认用户、默认主题等
        pass
    finally:
        db.close() 