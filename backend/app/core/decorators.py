"""
核心装饰器模块
提供通用的装饰器功能，如日志记录、异常处理等
"""

import functools
from typing import Callable, Any, Dict, Optional
from datetime import datetime

from app.utils.logger_helper import LoggerHelper
from app.utils.error_handler import ErrorHandler


def log_operation(operation_name: str):
    """
    记录操作日志的装饰器
    
    Args:
        operation_name: 操作名称
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            start_time = datetime.now()
            
            # 尝试从参数中获取user_id
            user_id = None
            if 'current_user' in kwargs and hasattr(kwargs['current_user'], 'id'):
                user_id = str(kwargs['current_user'].id)
            
            try:
                # 执行原函数
                result = await func(*args, **kwargs)
                
                # 记录成功日志
                if user_id:
                    LoggerHelper.log_upload_success(
                        operation=operation_name,
                        user_id=user_id,
                        result={"status": "success"},
                        start_time=start_time
                    )
                
                return result
                
            except Exception as e:
                # 记录错误并重新抛出
                if user_id:
                    ErrorHandler.handle_upload_error(
                        error=e,
                        operation=operation_name,
                        user_id=user_id,
                        start_time=start_time
                    )
                raise
        
        return wrapper
    return decorator


def handle_exceptions(operation_name: str, default_message: str = "操作失败"):
    """
    统一异常处理的装饰器
    
    Args:
        operation_name: 操作名称
        default_message: 默认错误消息
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            start_time = datetime.now()
            
            # 尝试从参数中获取user_id
            user_id = None
            if 'current_user' in kwargs and hasattr(kwargs['current_user'], 'id'):
                user_id = str(kwargs['current_user'].id)
            
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                raise ErrorHandler.handle_upload_error(
                    error=e,
                    operation=operation_name,
                    user_id=user_id,
                    start_time=start_time
                )
        
        return wrapper
    return decorator