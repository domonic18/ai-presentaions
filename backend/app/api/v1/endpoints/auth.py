"""
认证相关的API路由 - 优化日志版本
采用LoggerHelper统一日志管理
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.deps import get_db
from app.core.security import create_access_token
from app.schemas.user import Token, UserCreate, User
from app.services.user import UserService
from app.utils.logger_helper import LoggerHelper

router = APIRouter()


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_create: UserCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """用户注册"""
    user_service = UserService(db)
    
    # 记录API请求开始
    start_time = LoggerHelper.log_api_request(
        operation="用户注册",
        request=request,
        extra_data={"email": user_create.email}
    )
    
    try:
        user = await user_service.create(user_create)
        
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
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"注册失败: {str(e)}"
        ) from e


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """用户登录 - 使用OAuth2标准格式"""
    user_service = UserService(db)
    
    # 记录API请求开始
    start_time = LoggerHelper.log_api_request(
        operation="用户登录",
        request=request,
        extra_data={"email": form_data.username}
    )
    
    try:
        # 验证用户凭据
        user = await user_service.authenticate(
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
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录失败: {str(e)}"
        ) from e