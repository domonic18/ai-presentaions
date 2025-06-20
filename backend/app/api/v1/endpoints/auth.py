"""
认证相关的API路由
"""

from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.deps import get_db
from app.core.logging import get_logger
from app.core.security import create_access_token
from app.schemas.user import Token, UserCreate, User
from app.services.user import UserService
from app.utils.logging_utils import log_user_action

router = APIRouter()
logger = get_logger(__name__)


@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
async def register(
    user_create: UserCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """用户注册"""
    user_service = UserService(db)
    
    logger.info(
        message="用户注册请求",
        extra_data={"email": user_create.email},
        request_id=getattr(request.state, "request_id", None),
        operation="user_register_attempt"
    )
    
    try:
        user = await user_service.create(user_create)
        
        # 记录用户注册成功
        log_user_action(
            action="注册",
            user_id=str(user.id),
            details={"email": user.email, "full_name": user.full_name},
            request=request
        )
        
        logger.info(
            message="用户注册成功",
            extra_data={"user_id": str(user.id), "email": user.email},
            request_id=getattr(request.state, "request_id", None),
            operation="user_register_success"
        )
        
        return user
    except ValueError as e:
        error_msg = str(e)
        
        logger.warning(
            message="用户注册失败",
            extra_data={"email": user_create.email, "error": error_msg},
            request_id=getattr(request.state, "request_id", None),
            operation="user_register_failed"
        )
        
        if "邮箱" in error_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=error_msg
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=error_msg
            )
    except Exception as e:
        logger.error(
            message="用户注册系统错误",
            extra_data={"email": user_create.email},
            request_id=getattr(request.state, "request_id", None),
            operation="user_register_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"注册失败: {str(e)}"
        )


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """用户登录 - 使用OAuth2标准格式"""
    user_service = UserService(db)
    
    logger.info(
        message="用户登录请求",
        extra_data={"username": form_data.username},
        request_id=getattr(request.state, "request_id", None),
        operation="user_login_attempt"
    )
    
    user = await user_service.authenticate(form_data.username, form_data.password)
    
    if not user:
        logger.warning(
            message="用户登录失败 - 用户名或密码错误",
            extra_data={"username": form_data.username},
            request_id=getattr(request.state, "request_id", None),
            operation="user_login_failed"
        )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user_service.is_active(user):
        logger.warning(
            message="用户登录失败 - 用户已被禁用",
            extra_data={"username": form_data.username, "user_id": str(user.id)},
            request_id=getattr(request.state, "request_id", None),
            operation="user_login_inactive"
        )
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email},
        expires_delta=access_token_expires
    )
    
    # 记录登录成功
    log_user_action(
        action="登录",
        user_id=str(user.id),
        details={"email": user.email},
        request=request
    )
    
    logger.info(
        message="用户登录成功",
        extra_data={"user_id": str(user.id), "email": user.email},
        request_id=getattr(request.state, "request_id", None),
        operation="user_login_success"
    )
    
    return Token(
        access_token=access_token,
        token_type="bearer"
    ) 