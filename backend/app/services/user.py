"""
用户服务模块
包含用户相关的业务逻辑
"""

from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.logging import get_logger
from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.utils.logging_utils import log_business_operation


class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = get_logger(__name__)
    
    def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        self.logger.debug(
            message="查询用户信息",
            extra_data={"user_id": user_id},
            operation="user_get_by_id"
        )
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        self.logger.debug(
            message="根据邮箱查询用户",
            extra_data={"email": email},
            operation="user_get_by_email"
        )
        return self.db.query(User).filter(User.email == email).first()
    
    @log_business_operation("创建用户")
    def create(self, user_create: UserCreate) -> User:
        """创建用户"""
        # 再次检查邮箱是否已存在（防止并发问题）
        existing_user = self.get_by_email(user_create.email)
        if existing_user:
            self.logger.warning(
                message="创建用户失败 - 邮箱已存在",
                extra_data={"email": user_create.email},
                operation="user_create_duplicate"
            )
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
            
            self.logger.info(
                message="用户创建成功",
                extra_data={
                    "user_id": str(db_user.id),
                    "email": db_user.email,
                    "full_name": db_user.full_name
                },
                operation="user_create_success"
            )
            
            return db_user
        except IntegrityError as e:
            self.db.rollback()
            self.logger.warning(
                message="创建用户失败 - 数据库完整性错误",
                extra_data={"email": user_create.email},
                operation="user_create_integrity_error",
                exception=e
            )
            raise ValueError("邮箱已被注册")
        except Exception as e:
            self.db.rollback()
            self.logger.error(
                message="创建用户失败 - 系统错误",
                extra_data={"email": user_create.email},
                operation="user_create_error",
                exception=e
            )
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