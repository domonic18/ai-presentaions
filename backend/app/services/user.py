"""
用户服务模块
包含用户相关的业务逻辑
"""

from typing import Optional

from sqlalchemy.orm import Session

from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate


class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()
    
    def create(self, user_create: UserCreate) -> User:
        """创建新用户"""
        # 检查邮箱是否已存在
        if self.get_by_email(user_create.email):
            raise ValueError("邮箱已被注册")
        
        # 创建用户对象
        db_user = User(
            email=user_create.email,
            full_name=user_create.full_name,
            hashed_password=get_password_hash(user_create.password),
            preferences=user_create.preferences or {},
        )
        
        # 保存到数据库
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        
        return db_user
    
    def authenticate(self, email: str, password: str) -> Optional[User]:
        """用户认证"""
        user = self.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user
    
    def update(self, user_id: str, user_update: UserUpdate) -> Optional[User]:
        """更新用户信息"""
        user = self.get_by_id(user_id)
        if not user:
            return None
        
        # 更新字段
        if user_update.full_name is not None:
            user.full_name = user_update.full_name
        if user_update.preferences is not None:
            user.preferences = user_update.preferences
        
        # 保存更改
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def is_active(self, user: User) -> bool:
        """检查用户是否处于活跃状态"""
        return user.is_active 