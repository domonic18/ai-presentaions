"""
统一错误处理工具模块
提供标准化的异常处理和错误响应
"""

from fastapi import HTTPException, status
from typing import Dict, Any, Optional
from datetime import datetime

from app.schemas.common import ErrorResponse, ErrorCode
from app.core.logging import get_logger

logger = get_logger(__name__)


class ErrorHandler:
    """错误处理器"""
    
    @staticmethod
    def handle_upload_error(
        error: Exception,
        operation: str,
        user_id: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None,
        start_time: Optional[datetime] = None
    ) -> HTTPException:
        """
        处理上传相关错误
        
        Args:
            error: 原始异常
            operation: 操作名称
            user_id: 用户ID
            extra_data: 额外数据
            start_time: 开始时间
            
        Returns:
            HTTPException: 标准化的HTTP异常
        """
        # 如果已经是HTTPException，直接抛出
        if isinstance(error, HTTPException):
            return error
        
        # 计算执行时间
        execution_time = None
        if start_time:
            execution_time = (datetime.now() - start_time).total_seconds()
        
        # 准备日志数据
        log_data = extra_data or {}
        if execution_time:
            log_data["execution_time"] = execution_time
        log_data.update({
            "exception_type": type(error).__name__,
            "exception_message": str(error)
        })
        
        # 记录错误日志
        logger.error(
            f"{operation}系统错误",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_error",
            exception=error
        )
        
        # 返回标准化错误响应
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"{operation}失败: {str(error)}",
                error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                error_details=log_data
            ).model_dump()
        )
    
    @staticmethod
    def handle_validation_error(
        message: str,
        error_code: ErrorCode = ErrorCode.INVALID_REQUEST,
        error_details: Optional[Dict[str, Any]] = None,
        status_code: int = status.HTTP_400_BAD_REQUEST
    ) -> HTTPException:
        """
        处理验证错误
        
        Args:
            message: 错误消息
            error_code: 错误代码
            error_details: 错误详情
            status_code: HTTP状态码
            
        Returns:
            HTTPException: 标准化的HTTP异常
        """
        return HTTPException(
            status_code=status_code,
            detail=ErrorResponse(
                message=message,
                error_code=error_code,
                error_details=error_details or {}
            ).model_dump()
        )
    
    @staticmethod
    def handle_service_error(
        service_result: Dict[str, Any],
        operation: str,
        default_message: str = "操作失败"
    ) -> HTTPException:
        """
        处理服务层返回的错误结果
        
        Args:
            service_result: 服务层返回结果
            operation: 操作名称
            default_message: 默认错误消息
            
        Returns:
            HTTPException: 标准化的HTTP异常
        """
        error_message = service_result.get('message', default_message)
        
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"{operation}失败: {error_message}",
                error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                error_details={"service_error": service_result.get("message")}
            ).model_dump()
        )
    
    @staticmethod
    def handle_generation_error(
        error: Exception,
        operation: str,
        user_id: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None,
        start_time: Optional[datetime] = None
    ) -> HTTPException:
        """
        处理生成相关错误
        
        Args:
            error: 原始异常
            operation: 操作名称
            user_id: 用户ID
            extra_data: 额外数据
            start_time: 开始时间
            
        Returns:
            HTTPException: 标准化的HTTP异常
        """
        # 如果已经是HTTPException，直接抛出
        if isinstance(error, HTTPException):
            return error
        
        # 计算执行时间
        execution_time = None
        if start_time:
            execution_time = (datetime.now() - start_time).total_seconds()
        
        # 准备日志数据
        log_data = extra_data or {}
        if execution_time:
            log_data["execution_time"] = execution_time
        log_data.update({
            "exception_type": type(error).__name__,
            "exception_message": str(error)
        })
        
        # 记录错误日志
        logger.error(
            f"{operation}系统错误",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_error",
            exception=error
        )
        
        # 返回标准化错误响应
        return HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"{operation}失败: {str(error)}",
                error_code=ErrorCode.GENERATION_ERROR,
                error_details=log_data
            ).model_dump()
        )