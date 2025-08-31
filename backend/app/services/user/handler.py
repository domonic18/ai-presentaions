"""
用户处理器 - 处理用户相关的请求处理、日志记录和错误处理
采用薄路由、重服务的架构设计
"""

from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.user import UserUpdate, User
from app.services.user.service import UserService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper


class UserHandler:
    """用户处理器 - 处理用户相关的请求处理、日志记录和错误处理"""

    def __init__(self, db: AsyncSession):
        """
        初始化处理器

        Args:
            db: 数据库会话
        """
        self.db = db
        self.user_service = UserService(db)

    async def handle_get_user_by_id(
        self,
        user_id: str,
        request: Optional[Request] = None
    ) -> User:
        """
        处理获取用户详情请求

        Args:
            user_id: 用户ID
            request: FastAPI请求对象

        Returns:
            User: 用户详情
        """
        start_time = datetime.now()

        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取用户详情",
                request=request,
                extra_data={"user_id": user_id}
            )

            # 调用服务层获取用户详情
            user = await self.user_service.get_by_id(user_id)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取用户详情",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"user_id": user_id}
            )

            return user

        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取用户详情",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"user_id": user_id}
            )

            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取用户详情",
                user_id=user_id,
                extra_data={"user_id": user_id},
                start_time=start_time
            )

    async def handle_update_user(
        self,
        user_id: str,
        update_data: UserUpdate,
        request: Optional[Request] = None
    ) -> User:
        """
        处理更新用户请求

        Args:
            user_id: 用户ID
            update_data: 用户更新数据
            request: FastAPI请求对象

        Returns:
            User: 更新后的用户
        """
        start_time = datetime.now()

        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="更新用户信息",
                request=request,
                extra_data={"user_id": user_id}
            )

            # 调用服务层更新用户
            user = await self.user_service.update(user_id, update_data)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )

            # 记录用户行为
            LoggerHelper.log_user_action(
                action="更新用户信息",
                user_id=user_id,
                details={"user_id": user_id},
                request=request
            )

            # 记录数据操作
            LoggerHelper.log_data_operation(
                operation="update",
                entity_type="user",
                entity_id=user_id,
                user_id=user_id
            )

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="更新用户信息",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"user_id": user_id}
            )

            return user

        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="更新用户信息",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"user_id": user_id}
            )

            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="更新用户信息",
                user_id=user_id,
                extra_data={"user_id": user_id},
                start_time=start_time
            )

    async def handle_get_user_profile(
        self,
        user_id: str,
        request: Optional[Request] = None
    ) -> Dict[str, Any]:
        """
        处理获取用户个人资料请求

        Args:
            user_id: 用户ID
            request: FastAPI请求对象

        Returns:
            Dict[str, Any]: 用户个人资料
        """
        start_time = datetime.now()

        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="获取用户个人资料",
                request=request,
                extra_data={"user_id": user_id}
            )

            # 调用服务层获取用户详情
            user = await self.user_service.get_by_id(user_id)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )

            # 构建用户个人资料响应
            profile = {
                "id": str(user.id),
                "email": user.email,
                "name": user.name,
                "is_active": user.is_active,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None
            }

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取用户个人资料",
                start_time=start_time,
                user_id=user_id,
                request=request,
                result_data={"user_id": user_id}
            )

            return profile

        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取用户个人资料",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"user_id": user_id}
            )

            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="获取用户个人资料",
                user_id=user_id,
                extra_data={"user_id": user_id},
                start_time=start_time
            )
