"""
自定义主题Schema定义
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class CustomThemeBase(BaseModel):
    """自定义主题基础字段"""
    name: str = Field(..., min_length=1, max_length=255, description="主题名称")
    description: Optional[str] = Field(None, description="主题描述")
    logo_url: Optional[str] = Field(None, description="主题Logo URL")
    is_public: bool = Field(False, description="是否公开")
    theme_data: Dict[str, Any] = Field(..., description="主题数据配置")


class CustomThemeCreate(CustomThemeBase):
    """创建自定义主题请求"""
    pass


class CustomThemeUpdate(BaseModel):
    """更新自定义主题请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="主题名称")
    description: Optional[str] = Field(None, description="主题描述")
    logo_url: Optional[str] = Field(None, description="主题Logo URL")
    is_public: Optional[bool] = Field(None, description="是否公开")
    theme_data: Optional[Dict[str, Any]] = Field(None, description="主题数据配置")


class CustomThemeResponse(CustomThemeBase):
    """自定义主题响应"""
    id: str = Field(..., description="主题ID")
    user_id: str = Field(..., description="用户ID")
    user_name: Optional[str] = Field(None, description="用户名")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True
        
    @field_validator('user_name', mode='before')
    @classmethod
    def get_user_name(cls, v, info):
        """从关联的用户对象获取用户名"""
        # 如果已经有值，直接返回
        if v:
            return v
            
        # 尝试从user对象获取名称
        obj = info.data
        if hasattr(obj, 'user') and obj.user and hasattr(obj.user, 'name'):
            return obj.user.name
            
        # 默认返回Unknown
        return "Unknown"


class CustomThemeListResponse(BaseModel):
    """自定义主题列表响应"""
    themes: list[CustomThemeResponse] = Field(..., description="主题列表")
    total: int = Field(..., description="主题总数")
    
    class Config:
        from_attributes = True 