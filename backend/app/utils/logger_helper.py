"""
日志记录助手模块
提供标准化的日志记录功能
"""

from typing import Dict, Any, Optional, List
from datetime import datetime
from fastapi import UploadFile

from app.core.logging import get_logger

logger = get_logger(__name__)


class LoggerHelper:
    """日志记录助手"""
    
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