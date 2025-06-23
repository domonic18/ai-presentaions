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


class UnifiedLogger:
    """统一的业务日志记录器
    
    整合了结构化日志和业务操作追踪功能，为业务代码提供唯一的日志API
    """
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.module_name = name
        
    def _format_log(
        self, 
        level: str,
        message: str,
        extra_data: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None,
        operation: Optional[str] = None,
        action_type: Optional[str] = None
    ) -> Dict[str, Any]:
        """格式化日志数据"""
        log_data = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
            "service": "ai_ppt_backend",
            "module": self.module_name
        }
        
        if user_id:
            log_data["user_id"] = user_id
        if request_id:
            log_data["request_id"] = request_id
        if operation:
            log_data["operation"] = operation
        if action_type:
            log_data["action_type"] = action_type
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
    
    # 业务操作专用方法
    
    def user_action(
        self, 
        action: str, 
        user_id: str, 
        details: Optional[Dict[str, Any]] = None,
        request_id: Optional[str] = None
    ):
        """记录用户操作"""
        message = f"用户操作: {action}"
        self.info(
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
        self.info(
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
            self.error(
                message=f"{message} - 服务器错误",
                extra_data=extra_data,
                user_id=user_id,
                request_id=request_id,
                operation="api_call"
            )
        elif status_code >= 400:
            self.warning(
                message=f"{message} - 客户端错误",
                extra_data=extra_data,
                user_id=user_id,
                request_id=request_id,
                operation="api_call"
            )
        else:
            self.info(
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
        extra_data = {
            "operation": operation,
            "table": table
        }
        if details:
            extra_data.update(details)
        
        self.info(
            message=message,
            extra_data=extra_data,
            user_id=user_id,
            request_id=request_id,
            operation="database_operation"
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
        extra_data = {
            "operation": operation,
            "file_info": file_info
        }
        
        self.info(
            message=message,
            extra_data=extra_data,
            user_id=user_id,
            request_id=request_id,
            operation="file_operation"
        )
    
    def ai_operation(
        self,
        operation: str,
        model_name: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
        request_id: Optional[str] = None
    ):
        """记录AI操作"""
        message = f"AI操作: {operation}"
        extra_data = {
            "operation": operation
        }
        if model_name:
            extra_data["model_name"] = model_name
        if details:
            extra_data.update(details)
        
        self.info(
            message=message,
            extra_data=extra_data,
            user_id=user_id,
            request_id=request_id,
            operation="ai_operation"
        )


# 全局日志实例
_loggers: Dict[str, UnifiedLogger] = {}


def get_logger(name: str = __name__) -> UnifiedLogger:
    """获取统一的业务日志记录器
    
    Args:
        name: 日志记录器名称，通常使用模块名
        
    Returns:
        UnifiedLogger: 统一的业务日志记录器实例
    """
    if name not in _loggers:
        _loggers[name] = UnifiedLogger(name)
    return _loggers[name]


def setup_logging():
    """配置日志系统"""
    # 确保日志目录存在 - 指向项目根目录的workspace
    # __file__ 是 backend/app/core/logging.py
    # 需要向上4级目录到达项目根目录
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    log_dir = os.path.join(project_root, "workspace", "log")
    os.makedirs(log_dir, exist_ok=True)
    
    # 配置根日志记录器
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO if not settings.app_debug else logging.DEBUG)
    
    # 清除现有的处理器
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # 创建文件处理器
    log_file = os.path.join(log_dir, "backend.log")
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.INFO)
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO if not settings.app_debug else logging.DEBUG)
    
    # 创建格式化器
    formatter = logging.Formatter('%(message)s')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # 添加处理器到根日志记录器
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    # 设置第三方库的日志级别
    logging.getLogger("uvicorn").setLevel(logging.WARNING)
    logging.getLogger("fastapi").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy").setLevel(logging.WARNING)


# 向后兼容的别名和实例
StructuredLogger = UnifiedLogger  # 向后兼容
business_logger = get_logger("business")  # 向后兼容 