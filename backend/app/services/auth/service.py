"""
认证服务模块
包含认证相关的业务逻辑
"""

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.core.security import verify_password
from app.models.user import User
from app.repositories.user import UserRepository


class AuthService:
    """认证服务类 - 处理认证相关的业务逻辑"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repo = UserRepository(db)
        self.logger = get_logger(__name__)

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        用户认证 - 验证用户凭据

        Args:
            email: 用户邮箱
            password: 用户密码

        Returns:
            Optional[User]: 认证成功的用户，None表示认证失败
        """
        self.logger.debug(
            message="用户认证尝试",
            extra_data={"email": email},
            operation="user_authentication"
        )

        # 根据邮箱获取用户
        user = await self.user_repo.get_by_email(email)
        if not user:
            self.logger.warning(
                message="用户认证失败 - 邮箱不存在",
                extra_data={"email": email},
                operation="authentication_failed_email"
            )
            return None

        # 验证密码
        if not verify_password(password, user.password):
            self.logger.warning(
                message="用户认证失败 - 密码错误",
                extra_data={"email": email},
                operation="authentication_failed_password"
            )
            return None

        # 检查用户是否活跃
        if not user.is_active:
            self.logger.warning(
                message="用户认证失败 - 账户未激活",
                extra_data={"email": email},
                operation="authentication_failed_inactive"
            )
            return None

        self.logger.info(
            message="用户认证成功",
            extra_data={
                "user_id": str(user.id),
                "email": user.email
            },
            operation="authentication_success"
        )

        return user

    async def validate_user_credentials(self, email: str, password: str) -> bool:
        """
        验证用户凭据

        Args:
            email: 用户邮箱
            password: 用户密码

        Returns:
            bool: 凭据是否有效
        """
        user = await self.authenticate_user(email, password)
        return user is not None

    async def get_user_for_token(self, user_id: str) -> Optional[User]:
        """
        获取用于令牌创建的用户信息

        Args:
            user_id: 用户ID

        Returns:
            Optional[User]: 用户信息，None表示用户不存在或未激活
        """
        user = await self.user_repo.get_by_id(user_id)
        if not user or not user.is_active:
            return None
        return user
