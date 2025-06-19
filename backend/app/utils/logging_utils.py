"""
日志工具模块
提供便捷的日志记录函数和装饰器
"""

import functools
import time
from typing import Any, Callable, Dict, Optional

from fastapi import Request

from app.core.logging import business_logger, get_logger


def get_request_context(request: Request) -> Dict[str, Any]:
    """从请求中提取上下文信息"""
    context = {}
    
    # 获取请求ID
    if hasattr(request.state, "request_id"):
        context["request_id"] = request.state.request_id
    
    # 获取用户ID
    if hasattr(request.state, "user") and request.state.user:
        context["user_id"] = str(request.state.user.id)
    
    return context


def log_user_action(
    action: str,
    user_id: str,
    details: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None
):
    """记录用户操作的便捷函数"""
    request_id = None
    if request and hasattr(request.state, "request_id"):
        request_id = request.state.request_id
    
    business_logger.user_action(
        action=action,
        user_id=user_id,
        details=details,
        request_id=request_id
    )


def log_database_operation(
    operation: str,
    table: str,
    details: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None
):
    """记录数据库操作的便捷函数"""
    context = get_request_context(request) if request else {}
    
    business_logger.database_operation(
        operation=operation,
        table=table,
        details=details,
        user_id=context.get("user_id"),
        request_id=context.get("request_id")
    )


def log_file_operation(
    operation: str,
    file_info: Dict[str, Any],
    request: Optional[Request] = None
):
    """记录文件操作的便捷函数"""
    context = get_request_context(request) if request else {}
    
    business_logger.file_operation(
        operation=operation,
        file_info=file_info,
        user_id=context.get("user_id"),
        request_id=context.get("request_id")
    )


def log_business_operation(func_name: str = None):
    """业务操作日志装饰器"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            logger = get_logger(func.__module__)
            operation_name = func_name or f"{func.__module__}.{func.__name__}"
            
            start_time = time.time()
            
            try:
                logger.info(
                    message=f"开始执行业务操作: {operation_name}",
                    operation="business_operation_start"
                )
                
                result = await func(*args, **kwargs)
                
                execution_time = time.time() - start_time
                logger.info(
                    message=f"业务操作完成: {operation_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    message=f"业务操作失败: {operation_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_error",
                    exception=e
                )
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            logger = get_logger(func.__module__)
            operation_name = func_name or f"{func.__module__}.{func.__name__}"
            
            start_time = time.time()
            
            try:
                logger.info(
                    message=f"开始执行业务操作: {operation_name}",
                    operation="business_operation_start"
                )
                
                result = func(*args, **kwargs)
                
                execution_time = time.time() - start_time
                logger.info(
                    message=f"业务操作完成: {operation_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    message=f"业务操作失败: {operation_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_error",
                    exception=e
                )
                raise
        
        # 根据函数类型返回对应的包装器
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator 