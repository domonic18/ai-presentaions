"""
用户相关的Pydantic模型
用于API请求和响应的数据验证
"""

from datetime import datetime
from typing import Dict, Any, Optional, List

from pydantic import BaseModel, EmailStr, ConfigDict, field_validator


class UserPreferences(BaseModel):
    """用户偏好设置"""
    default_theme: Optional[str] = "professional"
    ai_models: Optional[Dict[str, str]] = {
        "text_model": "GPT-4o",
        "image_model": "DALL-E-3"
    }


class UserBase(BaseModel):
    """用户基础信息"""
    email: EmailStr
    name: str  # 改为name以匹配模型
    is_active: bool = True
    is_superuser: bool = False


class UserCreate(UserBase):
    """创建用户请求"""
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """验证密码强度"""
        if len(v) < 8:
            raise ValueError('密码长度至少为8个字符')
        return v
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """验证邮箱格式"""
        if not v or '@' not in v:
            raise ValueError('请输入有效的邮箱地址')
        return v.lower()


class UserUpdate(BaseModel):
    """更新用户请求"""
    name: Optional[str] = None  # 改为name以匹配模型
    preferences: Optional[Dict[str, Any]] = None


class User(UserBase):
    """用户响应模型"""
    id: str  # 修改为str类型以支持CUID格式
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
    token_type: str = "bearer"


class TokenData(BaseModel):
    """令牌数据"""
    email: Optional[str] = None 