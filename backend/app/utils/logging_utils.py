"""
日志工具模块
提供便捷的日志上下文提取和装饰器功能
"""

import functools
import time
from typing import Any, Callable, Dict, Optional

from fastapi import Request

from app.core.logging import get_logger


def get_request_context(request: Request) -> Dict[str, Any]:
    """从请求中提取上下文信息
    
    Args:
        request: FastAPI请求对象
        
    Returns:
        Dict[str, Any]: 包含request_id和user_id的上下文字典
    """
    context = {}
    
    # 获取请求ID
    if hasattr(request.state, "request_id"):
        context["request_id"] = request.state.request_id
    
    # 获取用户ID
    if hasattr(request.state, "user") and request.state.user:
        context["user_id"] = str(request.state.user.id)
    
    return context


def log_business_operation(operation_name: str = None):
    """业务操作日志装饰器
    
    自动记录业务操作的开始、完成和错误信息，包括执行时间
    
    Args:
        operation_name: 自定义操作名称，如果不提供则使用函数的模块和名称
    """
    def decorator(func: Callable) -> Callable:
        logger = get_logger(func.__module__)
        op_name = operation_name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                logger.info(
                    message=f"开始执行业务操作: {op_name}",
                    operation="business_operation_start"
                )
                
                result = await func(*args, **kwargs)
                
                execution_time = time.time() - start_time
                logger.info(
                    message=f"业务操作完成: {op_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    message=f"业务操作失败: {op_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_error",
                    exception=e
                )
                raise
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            
            try:
                logger.info(
                    message=f"开始执行业务操作: {op_name}",
                    operation="business_operation_start"
                )
                
                result = func(*args, **kwargs)
                
                execution_time = time.time() - start_time
                logger.info(
                    message=f"业务操作完成: {op_name}",
                    extra_data={"execution_time_ms": round(execution_time * 1000, 2)},
                    operation="business_operation_success"
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                logger.error(
                    message=f"业务操作失败: {op_name}",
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


# 向后兼容的便捷函数（已弃用，建议直接使用get_logger()）

def log_user_action(
    action: str,
    user_id: str,
    details: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None
):
    """记录用户操作的便捷函数
    
    [已弃用] 建议直接使用 get_logger().user_action()
    """
    import warnings
    warnings.warn(
        "log_user_action 已弃用，请使用 get_logger().user_action()",
        DeprecationWarning,
        stacklevel=2
    )
    
    logger = get_logger("deprecated")
    request_id = None
    if request and hasattr(request.state, "request_id"):
        request_id = request.state.request_id
    
    logger.user_action(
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
    """记录数据库操作的便捷函数
    
    [已弃用] 建议直接使用 get_logger().database_operation()
    """
    import warnings
    warnings.warn(
        "log_database_operation 已弃用，请使用 get_logger().database_operation()",
        DeprecationWarning,
        stacklevel=2
    )
    
    logger = get_logger("deprecated")
    context = get_request_context(request) if request else {}
    
    logger.database_operation(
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
    """记录文件操作的便捷函数
    
    [已弃用] 建议直接使用 get_logger().file_operation()
    """
    import warnings
    warnings.warn(
        "log_file_operation 已弃用，请使用 get_logger().file_operation()",
        DeprecationWarning,
        stacklevel=2
    )
    
    logger = get_logger("deprecated")
    context = get_request_context(request) if request else {}
    
    logger.file_operation(
        operation=operation,
        file_info=file_info,
        user_id=context.get("user_id"),
        request_id=context.get("request_id")
    ) 