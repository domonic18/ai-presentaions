"""
用户服务模块
包含用户相关的业务逻辑
"""

from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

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
        """创建用户"""
        # 再次检查邮箱是否已存在（防止并发问题）
        existing_user = self.get_by_email(user_create.email)
        if existing_user:
            raise ValueError("邮箱已被注册")
        
        hashed_password = get_password_hash(user_create.password)
        
        db_user = User(
            email=user_create.email,
            full_name=user_create.full_name,
            hashed_password=hashed_password,
            is_active=user_create.is_active
        )
        
        try:
            self.db.add(db_user)
            self.db.commit()
            self.db.refresh(db_user)
            return db_user
        except IntegrityError as e:
            self.db.rollback()
            raise ValueError("邮箱已被注册")
        except Exception as e:
            self.db.rollback()
            raise
    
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
        db_user = self.get_by_id(user_id)
        if not db_user:
            return None
        
        update_data = user_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_user, field, value)
        
        self.db.commit()
        self.db.refresh(db_user)
        return db_user
    
    def is_active(self, user: User) -> bool:
        """检查用户是否处于活跃状态"""
        return user.is_active 