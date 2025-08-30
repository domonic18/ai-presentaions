"""
图片上传API端点
专门处理用户图片上传相关的操作
"""

from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import asyncio

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.upload_service import ImageUploadService
from app.db.database import AsyncSessionLocal
from app.schemas.image_upload import (
    ImageUploadRequest,
    ImageUploadResponse, 
    PresignedUrlRequest,
    PresignedUrlResponse,
    BatchUploadResponse,
    BatchUploadItem
)
from app.schemas.image import ImageCreate
from app.schemas.common import StandardResponse, ErrorCode, ErrorResponse
from app.core.config import settings
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter(prefix="/upload", tags=["Image Upload"])


@router.post(
    "/",
    response_model=ImageUploadResponse,
    summary="用户上传图片",
    description="用户上传图片 - 创建数据库记录并上传到COS"
)
async def upload_image(
    file: UploadFile = File(..., description="要上传的图片文件"),
    description: Optional[str] = Form(None, description="图片描述或提示词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageUploadResponse:
    """
    用户上传图片 - 创建数据库记录并上传到COS
    
    功能流程：
    1. 验证文件格式和大小
    2. 上传到COS存储
    3. 创建数据库记录
    4. 返回图片信息
    
    Args:
        file: 上传的图片文件
        description: 图片描述或提示词
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageUploadResponse: 上传结果，包含图片ID和访问信息
        
    Raises:
        HTTPException: 当上传失败时抛出异常
    """
    start_time = datetime.now()
    
    try:
        logger.info(
            "用户图片上传请求",
            extra_data={
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": file.size,
                "user_id": current_user.id,
                "description": description
            },
            user_id=current_user.id,
            operation="user_image_upload_start"
        )
        
        # 验证文件
        _validate_uploaded_file(file)
        
        # 创建图片服务实例
        image_service = ImageUploadService(db)
        
        # 完整上传（COS + 数据库记录）- 业务逻辑
        upload_result = await image_service.upload_user_image(
            file=file,
            user_id=str(current_user.id),
            description=description
        )
        
        if not upload_result["success"]:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    message=f"图片上传失败: {upload_result.get('message', '未知错误')}",
                    error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                    error_details={"upload_error": upload_result.get("message")}
                ).model_dump()
            )
        
        # 获取结果信息
        image_id = upload_result["image_id"]
        access_url = upload_result["url"]
        cos_key = upload_result.get("cos_key", "")
        
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            "用户图片上传成功",
            extra_data={
                "image_id": image_id,
                "cos_key": cos_key,
                "filename": file.filename,
                "file_size": file.size,
                "upload_time": upload_time
            },
            user_id=current_user.id,
            operation="user_image_upload_success"
        )
        
        return ImageUploadResponse(
            success=upload_result["success"],
            image_id=image_id,
            image_url=access_url,
            cos_key=cos_key,
            message=upload_result["message"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "用户图片上传系统错误",
            extra_data={
                "filename": file.filename,
                "upload_time": upload_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            operation="user_image_upload_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"用户图片上传失败: {str(e)}",
                error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                error_details={
                    "filename": file.filename,
                    "upload_time": upload_time
                }
            ).model_dump()
        )


@router.post(
    "/presigned",
    response_model=PresignedUrlResponse,
    summary="获取预签名上传URL",
    description="生成COS预签名上传URL，用于前端直接上传"
)
async def get_presigned_upload_url(
    request: PresignedUrlRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> PresignedUrlResponse:
    """
    获取COS预签名上传URL
    
    功能流程：
    1. 验证文件信息
    2. 生成COS对象键
    3. 创建预签名上传URL
    4. 返回URL和相关信息
    
    Args:
        request: 预签名URL请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        PresignedUrlResponse: 预签名URL和相关信息
        
    Raises:
        HTTPException: 当生成失败时抛出异常
    """
    try:
        logger.info(
            "获取预签名上传URL请求",
            extra_data={
                "filename": request.filename,
                "content_type": request.content_type,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="get_presigned_upload_url"
        )
        
        # 验证文件类型
        if request.filename:
            file_extension = request.filename.split(".")[-1].lower()
            allowed_extensions = settings.image_formats
            
            if file_extension not in allowed_extensions:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=ErrorResponse(
                        message=f"不支持的图片格式。支持的格式: {', '.join(allowed_extensions)}",
                        error_code=ErrorCode.INVALID_IMAGE_FORMAT,
                        error_details={
                            "file_extension": file_extension,
                            "allowed_extensions": allowed_extensions
                        }
                    ).model_dump()
                )
        
        # 创建图片服务实例
        image_service = ImageUploadService(db)
        
        # 生成COS对象键
        cos_key = f"images/{current_user.id}/{datetime.now().strftime('%Y/%m/%d')}/{request.filename}"
        
        # 生成预签名上传URL
        expires_in = 3600  # 1小时
        upload_url = await image_service.generate_presigned_upload_url(
            cos_key, 
            expires=expires_in,
            operation="put"
        )
        
        expires_at = datetime.now() + timedelta(seconds=expires_in)
        
        logger.info(
            "生成预签名上传URL成功",
            extra_data={
                "cos_key": cos_key,
                "filename": request.filename,
                "expires_at": expires_at.isoformat()
            },
            user_id=current_user.id,
            operation="get_presigned_upload_url_success"
        )
        
        return PresignedUrlResponse(
            success=True,
            upload_url=upload_url,
            cos_key=cos_key,
            expires_at=expires_at.isoformat(),
            message="预签名上传URL生成成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "生成预签名上传URL失败",
            extra_data={
                "filename": request.filename,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"生成预签名上传URL失败: {str(e)}",
                error_code=ErrorCode.STORAGE_ERROR,
                error_details={"filename": request.filename}
            ).model_dump()
        )


@router.post(
    "/batch",
    response_model=StandardResponse,
    summary="批量上传图片",
    description="批量上传多张图片，支持并发处理和详细的错误报告"
)
async def batch_upload_images(
    files: list[UploadFile],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    批量上传图片
    
    功能流程：
    1. 验证所有文件格式和大小
    2. 并发上传到COS存储
    3. 批量创建数据库记录
    4. 返回详细的处理结果
    
    Args:
        files: 上传的图片文件列表
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 标准API响应，data中包含批量上传的详细结果
        
    Raises:
        HTTPException: 当批量上传失败时抛出异常
    """
    start_time = datetime.now()
    
    try:
        logger.info(
            "批量上传调试信息",
            extra_data={
                "files_received": len(files),
                "file_names": [f.filename for f in files] if files else [],
                "file_types": [f.content_type for f in files] if files else [],
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="batch_upload_debug"
        )
        
        # 检查是否接收到文件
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
        max_batch_size = settings.max_batch_upload_count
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
        
        logger.info(
            "批量图片上传请求",
            extra_data={
                "file_count": len(files),
                "filenames": [f.filename for f in files],
                "total_size": sum(f.size or 0 for f in files),
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="batch_image_upload_start"
        )
        
        # 为所有文件设置空描述
        descriptions = [None] * len(files)
        
        # 验证所有文件
        validation_errors = []
        for i, file in enumerate(files):
            try:
                _validate_uploaded_file(file)
            except HTTPException as e:
                validation_errors.append(BatchUploadItem(
                    filename=file.filename or f"file_{i}",
                    success=False,
                    message=f"文件验证失败: {e.detail.get('message', str(e.detail))}",
                    error_details=e.detail
                ))
        
        # 如果有验证错误，返回错误结果
        if validation_errors:
            logger.warning(
                "批量上传文件验证失败",
                extra_data={
                    "error_count": len(validation_errors),
                    "errors": [item.model_dump() for item in validation_errors]
                },
                user_id=current_user.id,
                operation="batch_upload_validation_failed"
            )
            
            return StandardResponse(
                status="error",
                message=f"文件验证失败，共 {len(validation_errors)} 个文件有问题",
                data={
                    "total_files": len(files),
                    "successful_uploads": 0,
                    "failed_uploads": len(validation_errors),
                    "results": [error.model_dump() for error in validation_errors]
                }
            )
        
        # 并发上传处理 - 为每个任务创建独立的数据库会话
        upload_tasks = []
        for i, (file, description) in enumerate(zip(files, descriptions)):
            # 为每个文件创建异步上传任务，使用独立的数据库会话
            task = _upload_single_file_with_new_session(
                file, str(current_user.id), description, i, db
            )
            upload_tasks.append(task)
        
        # 并发执行所有上传任务
        upload_results = await asyncio.gather(*upload_tasks, return_exceptions=True)
        
        # 处理上传结果
        successful_uploads = []
        failed_uploads = []
        
        for i, result in enumerate(upload_results):
            filename = files[i].filename or f"file_{i}"
            
            if isinstance(result, Exception):
                # 上传过程中出现异常
                failed_uploads.append(BatchUploadItem(
                    filename=filename,
                    success=False,
                    message=f"上传异常: {str(result)}",
                    error_details={"exception": type(result).__name__}
                ))
            elif isinstance(result, dict) and result.get("success"):
                # 上传成功
                successful_uploads.append(BatchUploadItem(
                    filename=filename,
                    success=True,
                    image_id=result.get("image_id"),
                    image_url=result.get("url"),
                    cos_key=result.get("cos_key"),
                    message="上传成功"
                ))
            else:
                # 上传失败
                failed_uploads.append(BatchUploadItem(
                    filename=filename,
                    success=False,
                    message=result.get("message", "上传失败"),
                    error_details=result.get("error_details", {})
                ))
        
        # 组合所有结果
        all_results = successful_uploads + failed_uploads
        
        upload_time = (datetime.now() - start_time).total_seconds()
        
        # 记录最终结果
        logger.info(
            "批量图片上传完成",
            extra_data={
                "total_files": len(files),
                "successful_uploads": len(successful_uploads),
                "failed_uploads": len(failed_uploads),
                "upload_time": upload_time
            },
            user_id=current_user.id,
            operation="batch_image_upload_complete"
        )
        
        # 返回批量上传结果
        is_success = len(successful_uploads) > 0
        message = f"批量上传完成：成功 {len(successful_uploads)} 个，失败 {len(failed_uploads)} 个"
        
        return StandardResponse(
            status="success" if is_success else "error",
            message=message,
            data={
                "total_files": len(files),
                "successful_uploads": len(successful_uploads),
                "failed_uploads": len(failed_uploads),
                "results": [result.model_dump() for result in all_results]
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "批量图片上传系统错误",
            extra_data={
                "file_count": len(files),
                "upload_time": upload_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            operation="batch_image_upload_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"批量图片上传失败: {str(e)}",
                error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                error_details={
                    "file_count": len(files),
                    "upload_time": upload_time
                }
            ).model_dump()
        )


async def _upload_single_file(
    image_service: ImageUploadService,
    file: UploadFile,
    user_id: str,
    description: Optional[str],
    index: int
) -> dict:
    """
    上传单个文件的异步函数
    
    Args:
        image_service: 图片上传服务实例
        file: 上传的文件
        user_id: 用户ID
        description: 文件描述
        index: 文件索引
        
    Returns:
        dict: 上传结果
    """
    try:
        # 重置文件指针位置（重要：并发上传时需要重置）
        await file.seek(0)
        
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


async def _upload_single_file_with_new_session(
    file: UploadFile,
    user_id: str,
    description: Optional[str],
    index: int,
    original_db: AsyncSession  # 原始会话，这里不使用，但保持兼容性
) -> dict:
    """
    为批量上传创建独立数据库会话的单文件上传函数
    
    Args:
        file: 上传的文件
        user_id: 用户ID
        description: 文件描述
        index: 文件索引
        original_db: 原始数据库会话（这里不使用，为了保持接口兼容性）
        
    Returns:
        dict: 上传结果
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


def _validate_uploaded_file(file: UploadFile) -> None:
    """
    验证上传的文件
    
    Args:
        file: 上传的文件
        
    Raises:
        HTTPException: 当文件验证失败时抛出异常
    """
    # 检查文件是否为空
    if file.size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=ErrorResponse(
                message="图片文件不能为空",
                error_code=ErrorCode.INVALID_REQUEST,
                error_details={"file_size": file.size}
            ).model_dump()
        )
    
    # 检查文件大小
    if file.size > settings.max_image_size:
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
    
    # 检查文件类型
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
