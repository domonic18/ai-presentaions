"""
认证相关的API路由 - 优化版本
采用薄路由、重服务的架构设计，使用AuthHandler处理业务逻辑
"""

from fastapi import APIRouter, Depends, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_db
from app.schemas.user import Token, UserCreate, User
from app.services.auth.handler import AuthHandler

router = APIRouter()


@router.post("/register", response_model=User)
async def register(
    user_create: UserCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """用户注册"""
    handler = AuthHandler(db)
    return await handler.handle_register(user_create, request)


@router.post("/login", response_model=Token)
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
) -> Token:
    """用户登录 - 使用OAuth2标准格式"""
    handler = AuthHandler(db)
    return await handler.handle_login(form_data, request)