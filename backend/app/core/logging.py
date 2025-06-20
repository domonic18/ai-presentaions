"""
统一日志管理模块
提供标准化的日志记录功能，支持结构化日志和业务节点追踪
"""

import json
import logging
import time
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import uuid4
import os
import sys

from app.core.config import settings


class StructuredLogger:
    """结构化日志记录器"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        
    def _format_log(
        self, 
        level: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None
    ) -> Dict[str, Any]:
        """格式化日志数据"""
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
            "service": "ai_ppt_backend",
        }
        
        if user_id:
            log_data["user_id"] = user_id
        if request_id:
            log_data["request_id"] = request_id
        if operation:
            log_data["operation"] = operation
        if extra_data:
            log_data["extra"] = extra_data
            
        return log_data
    
    def info(
        self, 
        message: str, 
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None
    ):
        """记录信息级别日志"""
        log_data = self._format_log("INFO", message, extra_data, user_id, request_id, operation)
        self.logger.info(json.dumps(log_data, ensure_ascii=False))
    
    def error(
        self, 
        message: str, 
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None,
        exception: Optional[Exception] = None
    ):
        """记录错误级别日志"""
        if exception:
            extra_data = extra_data or {}
            extra_data.update({
                "exception_type": type(exception).__name__,
                "exception_message": str(exception)
            })
        
        log_data = self._format_log("ERROR", message, extra_data, user_id, request_id, operation)
        self.logger.error(json.dumps(log_data, ensure_ascii=False))
    
    def warning(
        self, 
        message: str, 
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None
    ):
        """记录警告级别日志"""
        log_data = self._format_log("WARNING", message, extra_data, user_id, request_id, operation)
        self.logger.warning(json.dumps(log_data, ensure_ascii=False))
    
    def debug(
        self, 
        message: str, 
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None
    ):
        """记录调试级别日志"""
        if settings.app_debug:
            log_data = self._format_log("DEBUG", message, extra_data, user_id, request_id, operation)
            self.logger.debug(json.dumps(log_data, ensure_ascii=False))


class BusinessLogger:
    """业务日志记录器，专门用于业务操作追踪"""
    
    def __init__(self):
        self.logger = StructuredLogger("business")
    
    def user_action(
        self, 
        action: str, 
        user_id: str, 
        details: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None
    ):
        """记录用户操作"""
        message = f"用户操作: {action}"
        self.logger.info(
            message=message,
            extra_data=details,
            user_id=user_id,
            request_id=request_id,
            operation="user_action"
        )
    
    def system_event(
        self, 
        event: str, 
        details: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None
    ):
        """记录系统事件"""
        message = f"系统事件: {event}"
        self.logger.info(
            message=message,
            extra_data=details,
            request_id=request_id,
            operation="system_event"
        )
    
    def api_call(
        self, 
        method: str, 
        path: str, 
        status_code: int,
        response_time: float,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        error_details: Optional[Dict[str, Any]] = None
    ):
        """记录API调用"""
        message = f"API调用: {method} {path}"
        extra_data = {
            "method": method,
            "path": path,
            "status_code": status_code,
            "response_time_ms": round(response_time * 1000, 2)
        }
        
        if error_details:
            extra_data["error"] = error_details
        
        # 根据状态码决定日志级别
        if status_code >= 500:
            self.logger.error(
                message=f"{message} - 服务器错误",
                extra_data=extra_data,
                user_id=user_id,
                request_id=request_id,
                operation="api_call"
            )
        elif status_code >= 400:
            self.logger.warning(
                message=f"{message} - 客户端错误",
                extra_data=extra_data,
                user_id=user_id,
                request_id=request_id,
                operation="api_call"
            )
        else:
            self.logger.info(
                message=message,
                extra_data=extra_data,
                user_id=user_id,
                request_id=request_id,
                operation="api_call"
            )
    
    def database_operation(
        self, 
        operation: str, 
        table: str, 
        details: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None
    ):
        """记录数据库操作"""
        message = f"数据库操作: {operation} on {table}"
        self.logger.info(
            message=message,
            extra_data=details,
            user_id=user_id,
            request_id=request_id,
            operation="db_operation"
        )
    
    def file_operation(
        self, 
        operation: str, 
        file_info: Dict[str, Any],
        user_id: Optional[str] = None,
        request_id: Optional[str] = None
    ):
        """记录文件操作"""
        message = f"文件操作: {operation}"
        self.logger.info(
            message=message,
            extra_data=file_info,
            user_id=user_id,
            request_id=request_id,
            operation="file_operation"
        )


# 全局日志实例
def get_logger(name: str = __name__) -> StructuredLogger:
    """获取结构化日志记录器"""
    return StructuredLogger(name)


def get_business_logger() -> BusinessLogger:
    """获取业务日志记录器"""
    return BusinessLogger()


# 全局业务日志实例
business_logger = get_business_logger() 


def setup_logging():
    """配置应用的日志记录器"""
    # 确保日志目录存在
    log_dir = os.path.dirname(settings.log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
    
    # 移除所有现有的处理器，以避免重复日志
    root_logger = logging.getLogger()
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    # 对于结构化日志，我们不需要特定的格式化器，因为日志消息已经是JSON字符串
    # 但我们仍然可以为非结构化日志源设置一个基本格式
    plain_formatter = logging.Formatter(fmt='%(message)s')
    
    # 配置流处理器 (控制台输出)
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(plain_formatter)
    
    # 配置文件处理器
    file_handler = logging.FileHandler(settings.log_file, mode='a', encoding='utf-8')
    file_handler.setFormatter(plain_formatter)

    # 为根日志记录器添加处理器
    root_logger.addHandler(stream_handler)
    root_logger.addHandler(file_handler)
    root_logger.setLevel(getattr(logging, settings.log_level.upper()))

    # 设置特定库的日志级别，以减少冗余输出
    # 这些库默认使用标准日志记录器，因此它们的输出将由我们的处理器捕获
    libraries_to_quiet = [
        'uvicorn.access', 'uvicorn.error',
        'sqlalchemy.engine', 'sqlalchemy.dialects',
        'sqlalchemy.pool', 'sqlalchemy.orm'
    ]
    for lib_name in libraries_to_quiet:
        logging.getLogger(lib_name).setLevel(logging.WARNING)
    
    logger = get_logger(__name__)
    logger.info("日志系统配置完成", operation="logging_setup") 