"""
认证处理器 - 处理认证相关的请求处理、日志记录和错误处理
采用薄路由、重服务的架构设计
"""

from datetime import datetime, timedelta
from fastapi import HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token
from app.schemas.user import Token, UserCreate, User
from app.services.auth.service import AuthService
from app.services.user.service import UserService
from app.utils.error_handler import ErrorHandler
from app.utils.logger_helper import LoggerHelper


class AuthHandler:
    """认证处理器 - 处理认证相关的请求处理、日志记录和错误处理"""
    
    def __init__(self, db: AsyncSession):
        """
        初始化处理器
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.auth_service = AuthService(db)
        self.user_service = UserService(db)
    
    async def handle_register(
        self,
        user_create: UserCreate,
        request: Request
    ) -> User:
        """
        处理用户注册请求
        
        Args:
            user_create: 用户创建数据
            request: FastAPI请求对象
            
        Returns:
            User: 创建的用户
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="用户注册",
                request=request,
                extra_data={"email": user_create.email}
            )
            
            # 调用服务层创建用户
            user = await self.user_service.create(user_create)
            
            # 记录用户行为
            LoggerHelper.log_user_action(
                action="注册",
                user_id=str(user.id),
                details={"email": user.email, "name": user.name},
                request=request
            )
            
            # 记录数据操作
            LoggerHelper.log_data_operation(
                operation="create",
                entity_type="user",
                entity_id=str(user.id),
                user_id=str(user.id),
                extra_data={"email": user.email}
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="用户注册",
                start_time=start_time,
                user_id=str(user.id),
                request=request,
                result_data={"user_id": str(user.id), "email": user.email}
            )
            
            return user
            
        except ValueError as e:
            error_msg = str(e)
            
            # 记录安全事件（注册失败）
            LoggerHelper.log_security_event(
                event_type="注册失败",
                severity="warning",
                details={"email": user_create.email, "error": error_msg},
                request=request
            )
            
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="用户注册",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"email": user_create.email}
            )
            
            if "邮箱" in error_msg:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=error_msg
                ) from e
            else:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=error_msg
                ) from e
                
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="用户注册",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"email": user_create.email}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="用户注册",
                user_id=None,
                extra_data={"email": user_create.email},
                start_time=start_time
            )
    
    async def handle_login(
        self,
        form_data: OAuth2PasswordRequestForm,
        request: Request
    ) -> Token:
        """
        处理用户登录请求
        
        Args:
            form_data: OAuth2登录表单数据
            request: FastAPI请求对象
            
        Returns:
            Token: 访问令牌
        """
        start_time = datetime.now()
        
        try:
            # 记录API请求开始
            start_time = LoggerHelper.log_api_request(
                operation="用户登录",
                request=request,
                extra_data={"email": form_data.username}
            )
            
            # 验证用户凭据
            user = await self.auth_service.authenticate_user(
                email=form_data.username,
                password=form_data.password
            )
            
            if not user:
                # 记录安全事件（登录失败）
                LoggerHelper.log_security_event(
                    event_type="登录失败",
                    severity="warning",
                    details={
                        "email": form_data.username,
                        "reason": "用户名或密码错误"
                    },
                    request=request
                )
                
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户名或密码错误",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            
            # 创建访问令牌
            access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
            access_token = create_access_token(
                data={"sub": str(user.id)}, expires_delta=access_token_expires
            )
            
            # 记录用户行为
            LoggerHelper.log_user_action(
                action="登录",
                user_id=str(user.id),
                details={"email": user.email, "login_method": "password"},
                request=request
            )
            
            # 记录安全事件（登录成功）
            LoggerHelper.log_security_event(
                event_type="登录成功",
                user_id=str(user.id),
                severity="info",
                details={"email": user.email},
                request=request
            )
            
            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="用户登录",
                start_time=start_time,
                user_id=str(user.id),
                request=request,
                result_data={
                    "user_id": str(user.id),
                    "email": user.email,
                    "token_type": "bearer"
                }
            )
            
            return Token(
                access_token=access_token,
                token_type="bearer",
                expires_in=settings.access_token_expire_minutes * 60,
                user=user
            )
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="用户登录",
                error=e,
                start_time=start_time,
                request=request,
                extra_data={"email": form_data.username}
            )
            
            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="用户登录",
                user_id=None,
                extra_data={"email": form_data.username},
                start_time=start_time
            )
