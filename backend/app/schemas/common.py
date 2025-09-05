"""
通用Schema定义
包含标准化的响应格式和错误处理
"""

from typing import Optional, Any, Dict, Union
from pydantic import BaseModel, Field
from enum import Enum


class ResponseStatus(str, Enum):
    """响应状态枚举"""
    SUCCESS = "success"
    ERROR = "error"
    WARNING = "warning"


class ErrorCode(str, Enum):
    """错误码枚举"""
    # 通用错误
    INTERNAL_ERROR = "INTERNAL_ERROR"
    INVALID_REQUEST = "INVALID_REQUEST"
    PERMISSION_DENIED = "PERMISSION_DENIED"
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    
    # 认证相关
    UNAUTHORIZED = "UNAUTHORIZED"
    TOKEN_EXPIRED = "TOKEN_EXPIRED"
    INVALID_TOKEN = "INVALID_TOKEN"
    
    # 图片相关
    IMAGE_NOT_FOUND = "IMAGE_NOT_FOUND"
    IMAGE_UPLOAD_FAILED = "IMAGE_UPLOAD_FAILED"
    IMAGE_TOO_LARGE = "IMAGE_TOO_LARGE"
    INVALID_IMAGE_FORMAT = "INVALID_IMAGE_FORMAT"
    IMAGE_GENERATION_FAILED = "IMAGE_GENERATION_FAILED"
    
    # 存储相关
    STORAGE_ERROR = "STORAGE_ERROR"
    COS_UPLOAD_FAILED = "COS_UPLOAD_FAILED"
    COS_DOWNLOAD_FAILED = "COS_DOWNLOAD_FAILED"
    
    # 搜索相关
    SEARCH_FAILED = "SEARCH_FAILED"
    INVALID_SEARCH_QUERY = "INVALID_SEARCH_QUERY"
    
    # 生成相关
    GENERATION_ERROR = "GENERATION_ERROR"


class StandardResponse(BaseModel):
    """标准响应格式"""
    status: ResponseStatus = Field(..., description="响应状态")
    message: str = Field(..., description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")
    error_code: Optional[ErrorCode] = Field(None, description="错误码")
    error_details: Optional[Dict[str, Any]] = Field(None, description="错误详情")
    timestamp: Optional[str] = Field(None, description="响应时间戳")
    request_id: Optional[str] = Field(None, description="请求ID")
    
    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "status": "success",
                    "message": "操作成功",
                    "data": {"id": "123", "name": "example"},
                    "timestamp": "2024-01-01T12:00:00Z",
                    "request_id": "req_123456"
                },
                {
                    "status": "error",
                    "message": "图片上传失败",
                    "error_code": "IMAGE_UPLOAD_FAILED",
                    "error_details": {
                        "reason": "文件过大",
                        "max_size": "10MB"
                    },
                    "timestamp": "2024-01-01T12:00:00Z",
                    "request_id": "req_123456"
                }
            ]
        }


class SuccessResponse(StandardResponse):
    """成功响应"""
    status: ResponseStatus = Field(ResponseStatus.SUCCESS, description="响应状态")
    
    def __init__(self, message: str, data: Any = None, **kwargs):
        super().__init__(
            status=ResponseStatus.SUCCESS,
            message=message,
            data=data,
            **kwargs
        )


class ErrorResponse(StandardResponse):
    """错误响应"""
    status: ResponseStatus = Field(ResponseStatus.ERROR, description="响应状态")
    error_code: ErrorCode = Field(..., description="错误码")
    
    def __init__(self, message: str, error_code: ErrorCode, error_details: Dict[str, Any] = None, **kwargs):
        super().__init__(
            status=ResponseStatus.ERROR,
            message=message,
            error_code=error_code,
            error_details=error_details or {},
            **kwargs
        )


class PaginationRequest(BaseModel):
    """分页请求参数"""
    skip: int = Field(0, ge=0, description="跳过的记录数")
    limit: int = Field(20, ge=1, le=100, description="返回的记录数")
    
    class Config:
        json_schema_extra = {
            "example": {
                "skip": 0,
                "limit": 20
            }
        }


class PaginationResponse(BaseModel):
    """分页响应数据"""
    total: int = Field(..., description="总记录数")
    skip: int = Field(..., description="跳过的记录数")
    limit: int = Field(..., description="返回的记录数")
    has_next: bool = Field(..., description="是否有下一页")
    has_prev: bool = Field(..., description="是否有上一页")
    
    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel):
    """分页响应格式"""
    items: list = Field(..., description="数据列表")
    pagination: PaginationResponse = Field(..., description="分页信息")
    
    class Config:
        from_attributes = True


class HealthCheckResponse(BaseModel):
    """健康检查响应"""
    status: str = Field(..., description="服务状态")
    version: str = Field(..., description="服务版本")
    timestamp: str = Field(..., description="检查时间")
    dependencies: Dict[str, str] = Field(..., description="依赖服务状态")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "timestamp": "2024-01-01T12:00:00Z",
                "dependencies": {
                    "database": "healthy",
                    "redis": "healthy",
                    "cos": "healthy"
                }
            }
        }


class ValidationError(BaseModel):
    """字段校验错误"""
    field: str = Field(..., description="错误字段")
    message: str = Field(..., description="错误消息")
    value: Optional[Any] = Field(None, description="错误值")
    
    class Config:
        from_attributes = True


class ValidationErrorResponse(ErrorResponse):
    """校验错误响应"""
    validation_errors: list[ValidationError] = Field(..., description="校验错误列表")
    
    def __init__(self, validation_errors: list[ValidationError], **kwargs):
        super().__init__(
            message="请求参数校验失败",
            error_code=ErrorCode.INVALID_REQUEST,
            error_details={"validation_errors": [error.dict() for error in validation_errors]},
            **kwargs
        )
        self.validation_errors = validation_errors
