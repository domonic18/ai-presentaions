"""
日志中间件
自动记录API请求和响应，提供请求追踪功能
"""

import time
import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import business_logger, get_logger

logger = get_logger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """日志记录中间件"""
    
    def __init__(self, app, excluded_paths: set = None):
        super().__init__(app)
        # 默认排除的路径（如健康检查、静态文件等）
        self.excluded_paths = excluded_paths or {
            "/health",
            "/favicon.ico",
            "/uploads"
        }
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """处理请求并记录日志"""
        # 生成请求ID用于追踪
        request_id = str(uuid.uuid4())
        
        # 将请求ID添加到请求状态中，供后续使用
        request.state.request_id = request_id
        
        # 记录请求开始时间
        start_time = time.time()
        
        # 提取用户信息（如果有认证）
        user_id = None
        try:
            # 尝试从请求头获取用户信息
            auth_header = request.headers.get("authorization")
            if auth_header and hasattr(request.state, "user"):
                user_id = str(request.state.user.id)
        except Exception:
            # 忽略用户信息提取错误
            pass
        
        # 判断是否需要记录日志
        should_log = not any(
            request.url.path.startswith(excluded_path) 
            for excluded_path in self.excluded_paths
        )
        
        if should_log:
            # 记录请求开始
            request_details = {
                "method": request.method,
                "url": str(request.url),
                "path": request.url.path,
                "query_params": dict(request.query_params),
                "client_ip": self._get_client_ip(request),
                "user_agent": request.headers.get("user-agent")
            }
            
            logger.info(
                message="API请求开始",
                extra_data=request_details,
                user_id=user_id,
                request_id=request_id,
                operation="api_request_start"
            )
        
        # 处理请求
        response = None
        error_details = None
        
        try:
            response = await call_next(request)
        except Exception as e:
            # 记录异常
            error_details = {
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            }
            
            if should_log:
                logger.error(
                    message="API请求处理异常",
                    extra_data=error_details,
                    user_id=user_id,
                    request_id=request_id,
                    operation="api_request_error",
                    exception=e
                )
            
            # 重新抛出异常，让FastAPI处理
            raise
        finally:
            # 计算响应时间
            process_time = time.time() - start_time
            
            # 记录请求完成（如果有响应）
            if response and should_log:
                business_logger.api_call(
                    method=request.method,
                    path=request.url.path,
                    status_code=response.status_code,
                    response_time=process_time,
                    user_id=user_id,
                    request_id=request_id,
                    error_details=error_details
                )
        
        # 在响应头中添加请求ID，便于调试
        if response:
            response.headers["X-Request-ID"] = request_id
        
        return response
    
    def _get_client_ip(self, request: Request) -> str:
        """获取客户端IP地址"""
        # 检查代理头
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip
        
        # 返回直接连接的IP
        return request.client.host if request.client else "unknown" 