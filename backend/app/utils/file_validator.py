"""
文件验证工具模块
提供上传文件的验证功能
"""

from fastapi import UploadFile, HTTPException, status
from typing import List, Optional

from app.core.config import settings
from app.schemas.common import ErrorResponse, ErrorCode


class FileValidator:
    """文件验证器"""
    
    @staticmethod
    def validate_upload_file(file: UploadFile) -> None:
        """
        验证上传的文件
        
        Args:
            file: 上传的文件
            
        Raises:
            HTTPException: 当文件验证失败时抛出异常
        """
        FileValidator._check_file_empty(file)
        FileValidator._check_file_size(file)
        FileValidator._check_file_format(file)
    
    @staticmethod
    def validate_batch_files(files: List[UploadFile], max_count: Optional[int] = None) -> List[str]:
        """
        验证批量上传的文件
        
        Args:
            files: 上传的文件列表
            max_count: 最大文件数量限制
            
        Returns:
            List[str]: 验证错误信息列表
            
        Raises:
            HTTPException: 当批量验证失败时抛出异常
        """
        if not files:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorResponse(
                    message="没有接收到任何文件",
                    error_code=ErrorCode.INVALID_REQUEST,
                    error_details={"files_count": 0}
                ).model_dump()
            )
        
        # 验证文件数量限制
        max_batch_size = max_count or settings.max_batch_upload_count
        if len(files) > max_batch_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorResponse(
                    message=f"批量上传文件数量不能超过 {max_batch_size} 个",
                    error_code=ErrorCode.INVALID_REQUEST,
                    error_details={
                        "file_count": len(files),
                        "max_count": max_batch_size
                    }
                ).model_dump()
            )
        
        # 验证每个文件
        validation_errors = []
        for i, file in enumerate(files):
            try:
                FileValidator.validate_upload_file(file)
            except HTTPException as e:
                error_detail = e.detail
                if isinstance(error_detail, dict) and "message" in error_detail:
                    validation_errors.append(f"文件 {file.filename or f'file_{i}'}: {error_detail['message']}")
                else:
                    validation_errors.append(f"文件 {file.filename or f'file_{i}'}: 验证失败")
        
        return validation_errors
    
    @staticmethod
    def _check_file_empty(file: UploadFile) -> None:
        """检查文件是否为空"""
        if file.size == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=ErrorResponse(
                    message="图片文件不能为空",
                    error_code=ErrorCode.INVALID_REQUEST,
                    error_details={"file_size": file.size}
                ).model_dump()
            )
    
    @staticmethod
    def _check_file_size(file: UploadFile) -> None:
        """检查文件大小"""
        if file.size and file.size > settings.max_image_size:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=ErrorResponse(
                    message=f"图片文件过大，最大支持 {settings.max_image_size / 1024 / 1024}MB",
                    error_code=ErrorCode.IMAGE_TOO_LARGE,
                    error_details={
                        "file_size": file.size,
                        "max_size": settings.max_image_size
                    }
                ).model_dump()
            )
    
    @staticmethod
    def _check_file_format(file: UploadFile) -> None:
        """检查文件格式"""
        if file.filename:
            file_extension = file.filename.split(".")[-1].lower()
            allowed_extensions = settings.image_formats
            
            if file_extension not in allowed_extensions:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=ErrorResponse(
                        message=f"不支持的图片格式。支持的格式: {', '.join(allowed_extensions)}",
                        error_code=ErrorCode.INVALID_IMAGE_FORMAT,
                        error_details={
                            "file_extension": file_extension,
                            "allowed_extensions": allowed_extensions,
                            "filename": file.filename
                        }
                    ).model_dump()
                )