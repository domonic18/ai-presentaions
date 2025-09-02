"""
依赖注入模块
定义FastAPI的依赖项
"""

from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, status, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import verify_token
from app.db.database import get_db
from app.models.user import User
from app.services.user import UserService
from app.utils.logging_utils import get_logger

# 创建安全模式
security = HTTPBearer()
logger = get_logger(__name__)


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> User:
    """获取当前用户依赖"""
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用"
        )
    
    return user


async def get_current_user_from_query(
    db: AsyncSession = Depends(get_db),
    access_token: str = Query(..., description="访问令牌，用于SSE连接认证")
) -> User:
    """
    通过query参数获取当前用户依赖（专用于SSE连接）
    因为EventSource不支持自定义头部，只能通过query参数传递token
    """
    logger.info(
        message="🔑 SSE认证开始",
        extra_data={
            "has_token": access_token is not None,
            "token_length": len(access_token) if access_token else 0,
            "token_prefix": access_token[:10] + "..." if access_token and len(access_token) > 10 else access_token
        },
        operation="sse_auth_start"
    )
    
    payload = verify_token(access_token)
    
    if payload is None:
        logger.error(
            message="❌ SSE认证失败：token验证失败",
            extra_data={"token_prefix": access_token[:10] + "..." if access_token and len(access_token) > 10 else access_token},
            operation="sse_auth_token_invalid"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )
    
    user_id = payload.get("sub")
    if user_id is None:
        logger.error(
            message="❌ SSE认证失败：token中无用户ID信息",
            extra_data={"payload_keys": list(payload.keys()) if payload else []},
            operation="sse_auth_no_user_id"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭证",
        )
    
    logger.info(
        message="✅ Token验证成功，查找用户",
        extra_data={"user_id": user_id},
        operation="sse_auth_token_valid"
    )
    
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if user is None:
        logger.error(
            message="❌ SSE认证失败：用户不存在",
            extra_data={"email": email},
            operation="sse_auth_user_not_found"
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    if not user.is_active:
        logger.error(
            message="❌ SSE认证失败：用户已禁用",
            extra_data={"email": email, "user_id": str(user.id)},
            operation="sse_auth_user_inactive"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户已被禁用"
        )
    
    logger.info(
        message="✅ SSE认证成功",
        extra_data={
            "user_id": str(user.id),
            "email": user.email,
            "is_active": user.is_active
        },
        operation="sse_auth_success"
    )
    
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户依赖"""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="用户已被禁用"
        )
    return current_user 