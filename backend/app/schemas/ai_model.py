from typing import Optional
from pydantic import BaseModel, Field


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


class AIModelOut(AIModelBase):
    id: str

    class Config:
        from_attributes = True


