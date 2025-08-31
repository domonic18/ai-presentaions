"""
图片上传业务处理器
处理复杂的上传业务逻辑，支持单个和批量上传
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.image.upload_service import ImageUploadService
from app.utils.file_validator import FileValidator
from app.utils.logger_helper import LoggerHelper
from app.schemas.image_upload import BatchUploadItem
from app.db.database import AsyncSessionLocal


class ImageUploadHandler:
    """图片上传业务处理器"""
    
    def __init__(self, db: AsyncSession):
        """
        初始化处理器
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.image_service = ImageUploadService(db)
    
    async def handle_single_upload(
        self,
        file: UploadFile,
        user_id: str,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        处理单个文件上传
        
        Args:
            file: 上传的文件
            user_id: 用户ID
            description: 文件描述
            
        Returns:
            Dict[str, Any]: 上传结果
            
        Raises:
            HTTPException: 当上传失败时抛出异常
        """
        start_time = datetime.now()
        
        try:
            # 记录开始日志
            LoggerHelper.log_upload_start(
                operation="用户图片上传",
                user_id=user_id,
                file=file,
                extra_data={"description": description}
            )
            
            # 验证文件
            FileValidator.validate_upload_file(file)
            
            # 执行上传
            upload_result = await self.image_service.upload_user_image(
                file=file,
                user_id=user_id,
                description=description
            )
            
            if not upload_result["success"]:
                error_message = upload_result.get('message', '未知错误')
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"图片上传失败: {error_message}"
                )
            
            # 记录成功日志
            LoggerHelper.log_upload_success(
                operation="用户图片上传",
                user_id=user_id,
                result={
                    "image_id": upload_result["image_id"],
                    "cos_key": upload_result.get("cos_key", ""),
                    "filename": file.filename,
                    "file_size": file.size
                },
                start_time=start_time
            )
            
            return upload_result
            
        except HTTPException:
            raise
        except Exception as e:
            # 记录错误日志
            LoggerHelper.log_api_error(
                operation="用户图片上传",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=None,
                extra_data={"filename": file.filename}
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"图片上传失败: {str(e)}"
            )
    
    async def handle_batch_upload(
        self,
        files: List[UploadFile],
        user_id: str
    ) -> Dict[str, Any]:
        """
        处理批量文件上传
        
        Args:
            files: 上传的文件列表
            user_id: 用户ID
            
        Returns:
            Dict[str, Any]: 批量上传结果
            
        Raises:
            HTTPException: 当批量上传失败时抛出异常
        """
        start_time = datetime.now()
        
        try:
            # 记录调试信息
            LoggerHelper.log_debug_info(
                operation="批量上传",
                user_id=user_id,
                debug_data={
                    "files_received": len(files),
                    "file_names": [f.filename for f in files] if files else [],
                    "file_types": [f.content_type for f in files] if files else []
                }
            )
            
            # 记录开始日志
            LoggerHelper.log_upload_start(
                operation="批量图片上传",
                user_id=user_id,
                files=files
            )
            
            # 验证所有文件
            validation_errors = FileValidator.validate_batch_files(files)
            
            if validation_errors:
                LoggerHelper.log_validation_errors(
                    operation="批量图片上传",
                    user_id=user_id,
                    validation_errors=validation_errors
                )
                
                # 返回验证错误，不抛出异常
                validation_items = [
                    BatchUploadItem(
                        filename=f"file_{i}",
                        success=False,
                        message=error,
                        error_details={"validation_error": error}
                    ) for i, error in enumerate(validation_errors)
                ]
                
                return {
                    "successful_uploads": [],
                    "failed_uploads": validation_items,
                    "summary": {
                        "total": len(files),
                        "successful": 0,
                        "failed": len(validation_errors)
                    }
                }
            
            # 执行并发上传
            descriptions = [None] * len(files)  # 为所有文件设置空描述
            
            upload_tasks = [
                self._upload_single_file_with_session(file, user_id, desc, i)
                for i, (file, desc) in enumerate(zip(files, descriptions))
            ]
            
            # 等待所有上传任务完成
            upload_results = await asyncio.gather(*upload_tasks, return_exceptions=True)
            
            # 处理结果
            successful_uploads = []
            failed_uploads = []
            
            for i, result in enumerate(upload_results):
                filename = files[i].filename or f"file_{i}"
                
                if isinstance(result, Exception):
                    failed_uploads.append(BatchUploadItem(
                        filename=filename,
                        success=False,
                        message=str(result),
                        error_details={"exception": type(result).__name__}
                    ))
                elif isinstance(result, dict):
                    if result.get("success"):
                        successful_uploads.append(BatchUploadItem(
                            filename=filename,
                            success=True,
                            message=result.get("message", "上传成功"),
                            image_id=result.get("image_id"),
                            image_url=result.get("url"),
                            cos_key=result.get("cos_key")
                        ))
                    else:
                        failed_uploads.append(BatchUploadItem(
                            filename=filename,
                            success=False,
                            message=result.get("message", "上传失败"),
                            error_details=result.get("error_details", {})
                        ))
            
            # 记录批量结果日志
            LoggerHelper.log_batch_result(
                operation="批量图片上传",
                user_id=user_id,
                successful_uploads=[item.model_dump() for item in successful_uploads],
                failed_uploads=[item.model_dump() for item in failed_uploads],
                start_time=start_time,
                extra_data={"file_count": len(files)}
            )
            
            return {
                "successful_uploads": successful_uploads,
                "failed_uploads": failed_uploads,
                "summary": {
                    "total": len(files),
                    "successful": len(successful_uploads),
                    "failed": len(failed_uploads)
                }
            }
            
        except Exception as e:
            # 记录错误日志
            LoggerHelper.log_api_error(
                operation="批量图片上传",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=None,
                extra_data={"file_count": len(files)}
            )
            
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"批量图片上传失败: {str(e)}"
            )
    
    async def _upload_single_file_with_session(
        self,
        file: UploadFile,
        user_id: str,
        description: Optional[str],
        index: int
    ) -> Dict[str, Any]:
        """
        为批量上传创建独立数据库会话的单文件上传函数
        
        Args:
            file: 上传的文件
            user_id: 用户ID
            description: 文件描述
            index: 文件索引
            
        Returns:
            Dict[str, Any]: 上传结果
        """
        # 创建独立的数据库会话
        async with AsyncSessionLocal() as db_session:
            try:
                # 重置文件指针位置（重要：并发上传时需要重置）
                await file.seek(0)
                
                # 为这个任务创建独立的图片服务实例
                image_service = ImageUploadService(db_session)
                
                # 执行单个文件上传
                result = await image_service.upload_user_image(
                    file=file,
                    user_id=user_id,
                    description=description
                )
                
                return result
                
            except Exception as e:
                return {
                    "success": False,
                    "message": str(e),
                    "error_details": {
                        "exception": type(e).__name__,
                        "index": index
                    }
                }