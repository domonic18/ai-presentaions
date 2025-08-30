"""
数据库初始化模块
"""

from sqlalchemy.orm import Session
from sqlalchemy.exc import NoResultFound

from app.core.config import settings
from app.db.database import SessionLocal, sync_engine
from app.models.user import User
from app.core.security import get_password_hash
from app.utils.cuid import generate_cuid
from app.models.presentation import Presentation


def init_db() -> None:
    """初始化数据库"""
    # 导入所有模型，确保它们在创建表时被注册
    from app.models import user, presentation
    from app.models import image  # 确保图片模型被注册
    
    # 创建所有表
    from app.db.database import Base
    Base.metadata.create_all(bind=sync_engine)


def create_initial_data() -> None:
    """创建初始数据"""
    db = SessionLocal()
    try:
        # 创建默认管理员账号（若不存在）
        admin_email = "admin@ai-ppt.local"
        try:
            user = db.query(User).filter(User.email == admin_email).one()
        except NoResultFound:
            user = None

        if user is None:
            admin = User(
                id=generate_cuid(),
                email=admin_email,
                name="Administrator",
                password=get_password_hash("admin123"),
                role="ADMIN",
                is_active=True,
                is_superuser=True,
            )
            db.add(admin)
            db.commit()
    finally:
        db.close() 