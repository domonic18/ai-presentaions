"""
日志记录助手模块 - 扩展版本
提供标准化的日志记录功能，支持各种业务场景
"""

from typing import Dict, Any, Optional, List, Union
from datetime import datetime
from fastapi import UploadFile, Request

from app.core.logging import get_logger

logger = get_logger(__name__)


class LoggerHelper:
    """日志记录助手 - 支持多种业务场景"""
    
    @staticmethod
    def log_upload_start(
        operation: str,
        user_id: str,
        file: Optional[UploadFile] = None,
        files: Optional[List[UploadFile]] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录上传开始日志
        
        Args:
            operation: 操作名称
            user_id: 用户ID
            file: 单个文件（可选）
            files: 文件列表（可选）
            extra_data: 额外数据
        """
        log_data = extra_data or {}
        
        if file:
            log_data.update({
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": file.size
            })
        elif files:
            log_data.update({
                "file_count": len(files),
                "filenames": [f.filename for f in files],
                "total_size": sum(f.size or 0 for f in files),
                "file_types": [f.content_type for f in files]
            })
        
        log_data["user_id"] = user_id
        
        logger.info(
            f"{operation}请求",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_start"
        )
    
    @staticmethod
    def log_upload_success(
        operation: str,
        user_id: str,
        result: Dict[str, Any],
        start_time: datetime,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录上传成功日志
        
        Args:
            operation: 操作名称
            user_id: 用户ID
            result: 操作结果
            start_time: 开始时间
            extra_data: 额外数据
        """
        execution_time = (datetime.now() - start_time).total_seconds()
        
        log_data = extra_data or {}
        log_data.update({
            "execution_time": execution_time,
            "result": result
        })
        
        logger.info(
            f"{operation}成功",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_success"
        )
    
    @staticmethod
    def log_validation_errors(
        operation: str,
        user_id: str,
        validation_errors: List[str],
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录验证错误日志
        
        Args:
            operation: 操作名称
            user_id: 用户ID
            validation_errors: 验证错误列表
            extra_data: 额外数据
        """
        log_data = extra_data or {}
        log_data.update({
            "validation_errors": validation_errors,
            "error_count": len(validation_errors)
        })
        
        logger.warning(
            f"{operation}验证失败",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_validation_failed"
        )
    
    @staticmethod
    def log_batch_result(
        operation: str,
        user_id: str,
        successful_uploads: List[Dict[str, Any]],
        failed_uploads: List[Dict[str, Any]],
        start_time: datetime,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录批量操作结果日志
        
        Args:
            operation: 操作名称
            user_id: 用户ID
            successful_uploads: 成功上传列表
            failed_uploads: 失败上传列表
            start_time: 开始时间
            extra_data: 额外数据
        """
        execution_time = (datetime.now() - start_time).total_seconds()
        
        log_data = extra_data or {}
        log_data.update({
            "execution_time": execution_time,
            "total_files": len(successful_uploads) + len(failed_uploads),
            "successful_count": len(successful_uploads),
            "failed_count": len(failed_uploads),
            "success_rate": len(successful_uploads) / (len(successful_uploads) + len(failed_uploads)) * 100 if (len(successful_uploads) + len(failed_uploads)) > 0 else 0
        })
        
        logger.info(
            f"{operation}批量处理完成",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation}_batch_completed"
        )
    
    @staticmethod
    def log_debug_info(
        operation: str,
        user_id: str,
        debug_data: Dict[str, Any]
    ) -> None:
        """
        记录调试信息
        
        Args:
            operation: 操作名称
            user_id: 用户ID
            debug_data: 调试数据
        """
        logger.info(
            f"{operation}调试信息",
            extra_data=debug_data,
            user_id=user_id,
            operation=f"{operation}_debug"
        )
    
    # ==================== 通用业务场景日志方法 ====================
    
    @staticmethod
    def log_api_request(
        operation: str,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> datetime:
        """
        记录API请求开始日志
        
        Args:
            operation: 操作名称
            user_id: 用户ID（可选）
            request: FastAPI请求对象（可选）
            extra_data: 额外数据
            
        Returns:
            datetime: 请求开始时间
        """
        start_time = datetime.now()
        log_data = extra_data or {}
        
        if request:
            request_id = getattr(request.state, "request_id", None)
            log_data["request_id"] = request_id
        
        logger.info(
            f"{operation}请求",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation.lower().replace(' ', '_')}_request"
        )
        
        return start_time
    
    @staticmethod
    def log_api_success(
        operation: str,
        start_time: datetime,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        result_data: Optional[Dict[str, Any]] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录API成功响应日志
        
        Args:
            operation: 操作名称
            start_time: 请求开始时间
            user_id: 用户ID（可选）
            request: FastAPI请求对象（可选）
            result_data: 结果数据
            extra_data: 额外数据
        """
        execution_time = (datetime.now() - start_time).total_seconds()
        
        log_data = extra_data or {}
        log_data["execution_time"] = execution_time
        
        if result_data:
            log_data.update(result_data)
            
        if request:
            request_id = getattr(request.state, "request_id", None)
            log_data["request_id"] = request_id
        
        logger.info(
            f"{operation}成功",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation.lower().replace(' ', '_')}_success"
        )
    
    @staticmethod
    def log_api_error(
        operation: str,
        error: Exception,
        start_time: datetime,
        user_id: Optional[str] = None,
        request: Optional[Request] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录API错误日志
        
        Args:
            operation: 操作名称
            error: 异常对象
            start_time: 请求开始时间
            user_id: 用户ID（可选）
            request: FastAPI请求对象（可选）
            extra_data: 额外数据
        """
        execution_time = (datetime.now() - start_time).total_seconds()
        
        log_data = extra_data or {}
        log_data.update({
            "execution_time": execution_time,
            "exception_type": type(error).__name__,
            "exception_message": str(error)
        })
        
        if request:
            request_id = getattr(request.state, "request_id", None)
            log_data["request_id"] = request_id
        
        logger.error(
            f"{operation}失败",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{operation.lower().replace(' ', '_')}_error",
            exception=error
        )
    
    @staticmethod
    def log_user_action(
        action: str,
        user_id: str,
        details: Optional[Dict[str, Any]] = None,
        request: Optional[Request] = None
    ) -> None:
        """
        记录用户行为日志
        
        Args:
            action: 用户行为
            user_id: 用户ID
            details: 行为详情
            request: FastAPI请求对象（可选）
        """
        log_data = details or {}
        
        if request:
            request_id = getattr(request.state, "request_id", None)
            log_data["request_id"] = request_id
        
        logger.user_action(
            action=action,
            user_id=user_id,
            details=log_data,
            request_id=log_data.get("request_id")
        )
    
    @staticmethod
    def log_data_operation(
        operation: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        user_id: Optional[str] = None,
        changes: Optional[Dict[str, Any]] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录数据操作日志（CRUD操作）
        
        Args:
            operation: 操作类型（create/read/update/delete）
            entity_type: 实体类型（如：presentation, user, image）
            entity_id: 实体ID（可选）
            user_id: 用户ID（可选）
            changes: 变更内容（可选）
            extra_data: 额外数据
        """
        log_data = extra_data or {}
        log_data.update({
            "entity_type": entity_type,
            "operation": operation
        })
        
        if entity_id:
            log_data["entity_id"] = entity_id
        if changes:
            log_data["changes"] = changes
        
        logger.info(
            f"{operation.capitalize()} {entity_type}",
            extra_data=log_data,
            user_id=user_id,
            operation=f"{entity_type}_{operation}"
        )
    
    @staticmethod
    def log_service_call(
        service_name: str,
        method: str,
        user_id: Optional[str] = None,
        parameters: Optional[Dict[str, Any]] = None,
        result: Optional[Dict[str, Any]] = None,
        execution_time: Optional[float] = None
    ) -> None:
        """
        记录服务调用日志
        
        Args:
            service_name: 服务名称
            method: 方法名称
            user_id: 用户ID（可选）
            parameters: 调用参数（可选）
            result: 调用结果（可选）
            execution_time: 执行时间（可选）
        """
        log_data = {
            "service": service_name,
            "method": method
        }
        
        if parameters:
            log_data["parameters"] = parameters
        if result:
            log_data["result"] = result
        if execution_time:
            log_data["execution_time"] = execution_time
        
        logger.info(
            f"服务调用: {service_name}.{method}",
            extra_data=log_data,
            user_id=user_id,
            operation=f"service_call_{service_name}_{method}"
        )
    
    @staticmethod
    def log_performance_metric(
        operation: str,
        execution_time: float,
        user_id: Optional[str] = None,
        metrics: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录性能指标日志
        
        Args:
            operation: 操作名称
            execution_time: 执行时间
            user_id: 用户ID（可选）
            metrics: 其他性能指标
        """
        log_data = {
            "execution_time": execution_time,
            "operation": operation
        }
        
        if metrics:
            log_data.update(metrics)
        
        logger.info(
            f"性能指标: {operation}",
            extra_data=log_data,
            user_id=user_id,
            operation=f"performance_{operation.lower().replace(' ', '_')}"
        )
    
    @staticmethod
    def log_error(
        message: str,
        error: Exception,
        user_id: Optional[str] = None,
        operation: Optional[str] = None,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        记录错误日志
        
        Args:
            message: 错误消息
            error: 异常对象
            user_id: 用户ID（可选）
            operation: 操作名称（可选）
            extra_data: 额外数据（可选）
        """
        log_data = extra_data or {}
        log_data.update({
            "exception_type": type(error).__name__,
            "exception_message": str(error)
        })
        
        logger.error(
            message=message,
            extra_data=log_data,
            user_id=user_id,
            operation=operation or "error_log",
            exception=error
        )

    @staticmethod
    def log_security_event(
        event_type: str,
        user_id: Optional[str] = None,
        severity: str = "info",
        details: Optional[Dict[str, Any]] = None,
        request: Optional[Request] = None
    ) -> None:
        """
        记录安全事件日志
        
        Args:
            event_type: 事件类型
            user_id: 用户ID（可选）
            severity: 严重程度（info/warning/error）
            details: 事件详情
            request: FastAPI请求对象（可选）
        """
        log_data = details or {}
        log_data["event_type"] = event_type
        
        if request:
            request_id = getattr(request.state, "request_id", None)
            log_data["request_id"] = request_id
        
        if severity == "error":
            logger.error(
                f"安全事件: {event_type}",
                extra_data=log_data,
                user_id=user_id,
                operation=f"security_{event_type.lower().replace(' ', '_')}"
            )
        elif severity == "warning":
            logger.warning(
                f"安全事件: {event_type}",
                extra_data=log_data,
                user_id=user_id,
                operation=f"security_{event_type.lower().replace(' ', '_')}"
            )
        else:
            logger.info(
                f"安全事件: {event_type}",
                extra_data=log_data,
                user_id=user_id,
                operation=f"security_{event_type.lower().replace(' ', '_')}"
            )

    # ==================== 图片生成相关日志方法 ====================

    @staticmethod
    def log_image_generation_failure(
        prompt: str, 
        error: Optional[str] = None,
        user_id: Optional[str] = None,
        operation: str = "image_generation_failed"
    ) -> None:
        """
        记录图片生成失败日志
        
        Args:
            prompt: 图片生成提示词
            error: 错误信息
            user_id: 用户ID
            operation: 操作名称
        """
        logger.warning(
            message="图片生成失败",
            extra_data={
                "prompt": prompt[:100],  # 截断长提示词
                "error": error or "未知错误"
            },
            operation=operation,
            user_id=user_id
        )

    @staticmethod
    def log_image_generation_error(
        prompt: str, 
        error: str,
        user_id: Optional[str] = None,
        operation: str = "image_generation_error"
    ) -> None:
        """
        记录图片生成错误日志
        
        Args:
            prompt: 图片生成提示词
            error: 错误信息
            user_id: 用户ID
            operation: 操作名称
        """
        logger.warning(
            message="图片生成失败",
            extra_data={
                "prompt": prompt[:100],  # 截断长提示词
                "error": error
            },
            operation=operation,
            user_id=user_id
        )

    @staticmethod
    def log_no_image_model_specified(
        user_id: Optional[str] = None,
        operation: str = "no_image_model_specified"
    ) -> None:
        """
        记录未指定图片生成模型日志
        
        Args:
            user_id: 用户ID
            operation: 操作名称
        """
        logger.warning(
            message="未指定图片生成模型",
            operation=operation,
            user_id=user_id
        )