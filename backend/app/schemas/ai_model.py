from typing import Optional
from pydantic import BaseModel, Field, field_validator


class AIModelBase(BaseModel):
    model_type: str = Field(description="text|image|embedding")
    name: str
    provider: str
    base_url: str
    description: Optional[str] = None
    enabled: bool = True
    is_default: bool = False
    # 可选参数
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    quality: Optional[str] = None
    size: Optional[str] = None

    @field_validator('base_url')
    @classmethod
    def validate_base_url(cls, v: str) -> str:
        """验证base_url包含协议前缀"""
        if v:
            # 清理base_url：去除前后空格
            v = v.strip()
            if not v.startswith(('http://', 'https://')):
                # 如果没有协议前缀，默认使用https
                v = f"https://{v}"
        return v


class AIModelCreate(AIModelBase):
    api_key: Optional[str] = None


class AIModelUpdate(BaseModel):
    provider: Optional[str] = None
    base_url: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None
    is_default: Optional[bool] = None
    api_key: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    quality: Optional[str] = None
    size: Optional[str] = None

    @field_validator('base_url')
    @classmethod
    def validate_base_url(cls, v: Optional[str]) -> Optional[str]:
        """验证base_url包含协议前缀"""
        if v:
            # 清理base_url：去除前后空格
            v = v.strip()
            if not v.startswith(('http://', 'https://')):
                # 如果没有协议前缀，默认使用https
                v = f"https://{v}"
        return v


class AIModelOut(AIModelBase):
    id: str

    class Config:
        from_attributes = True


