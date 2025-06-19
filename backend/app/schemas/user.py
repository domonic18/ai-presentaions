"""
用户相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, ConfigDict


class UserBase(BaseModel):
    """用户基础信息"""
    email: EmailStr
    full_name: str
    is_active: bool = True


class UserCreate(UserBase):
    """创建用户请求"""
    password: str


class UserUpdate(BaseModel):
    """更新用户请求"""
    full_name: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


class User(UserBase):
    """用户响应模型"""
    id: str
    preferences: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    """用户登录请求"""
    email: EmailStr
    password: str


class Token(BaseModel):
    """认证令牌响应"""
    access_token: str
    token_type: str


class TokenData(BaseModel):
    """令牌数据"""
    email: Optional[str] = None 