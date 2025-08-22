"""
用户服务模块
包含用户相关的业务逻辑
"""

from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError

from app.core.logging import get_logger
from app.core.security import get_password_hash, verify_password
from app.models.user import User
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, UserUpdate
from app.utils.logging_utils import log_business_operation


class UserService:
    """用户服务类"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.logger = get_logger(__name__)
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        self.logger.debug(
            message="查询用户信息",
            extra_data={"user_id": user_id},
            operation="user_get_by_id"
        )
        return await self.user_repo.get_by_id(user_id)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        self.logger.debug(
            message="根据邮箱查询用户",
            extra_data={"email": email},
            operation="user_get_by_email"
        )
        return await self.user_repo.get_by_email(email)
    
    @log_business_operation("创建用户")
    async def create(self, user_create: UserCreate) -> User:
        """创建用户"""
        # 再次检查邮箱是否已存在（防止并发问题）
        existing_user = await self.get_by_email(user_create.email)
        if existing_user:
            self.logger.warning(
                message="创建用户失败 - 邮箱已存在",
                extra_data={"email": user_create.email},
                operation="user_create_duplicate"
            )
            raise ValueError("邮箱已被注册")
        
        hashed_password = get_password_hash(user_create.password)
        
        try:
            db_user = await self.user_repo.create(
                email=user_create.email,
                name=user_create.name,  # 改为name字段
                password=hashed_password,  # 改为password字段
                is_active=user_create.is_active
            )
            
            self.logger.info(
                message="用户创建成功",
                extra_data={
                    "user_id": str(db_user.id),
                    "email": db_user.email,
                    "name": db_user.name  # 改为name字段
                },
                operation="user_create_success"
            )
            
            return db_user
        except IntegrityError as e:
            await self.db.rollback()
            self.logger.warning(
                message="创建用户失败 - 数据库完整性错误",
                extra_data={"email": user_create.email, "error": str(e)},
                operation="user_create_integrity_error"
            )
            raise ValueError("邮箱已被注册")
        except Exception as e:
            await self.db.rollback()
            self.logger.error(
                message="创建用户失败 - 系统错误",
                extra_data={"email": user_create.email, "error": str(e)},
                operation="user_create_error"
            )
            raise
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """用户认证"""
        user = await self.get_by_email(email)
        if not user:
            return None
        if not verify_password(password, user.password):  # 改为password字段
            return None
        return user
    
    async def update(self, user_id: str, user_update: UserUpdate) -> Optional[User]:
        """更新用户信息"""
        update_data = user_update.model_dump(exclude_unset=True)
        return await self.user_repo.update(user_id, **update_data)
    
    def is_active(self, user: User) -> bool:
        """检查用户是否处于活跃状态"""
        return user.is_active 