"""
图片上传API端点
专门处理用户图片上传相关的操作
"""

from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Form
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.service import GeneratedImageService
from app.schemas.image_upload import (
    ImageUploadRequest,
    ImageUploadResponse, 
    PresignedUrlRequest,
    PresignedUrlResponse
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
    summary="上传图片文件",
    description="上传图片文件到COS对象存储，但不创建数据库记录"
)
async def upload_image(
    file: UploadFile = File(..., description="要上传的图片文件"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageUploadResponse:
    """
    上传图片文件到COS对象存储
    
    功能流程：
    1. 验证文件格式和大小
    2. 上传到COS存储
    3. 返回文件访问URL
    
    Args:
        file: 上传的图片文件
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageUploadResponse: 上传结果，包含COS访问URL和元数据
        
    Raises:
        HTTPException: 当上传失败时抛出异常
    """
    start_time = datetime.now()
    
    try:
        logger.info(
            "图片上传请求",
            extra_data={
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": file.size,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="image_upload_start"
        )
        
        # 验证文件
        _validate_uploaded_file(file)
        
        # 读取文件内容
        content = await file.read()
        
        # 创建图片服务实例
        image_service = GeneratedImageService(db)
        
        # 上传到COS
        upload_result = await image_service.cos_storage.upload_image(
            image_data=content,
            user_id=str(current_user.id),
            prompt=f"uploaded_{file.filename}",
            model_name="user_upload",
            content_type=file.content_type or 'image/jpeg'
        )
        
        # 生成预签名URL
        cos_key = upload_result["cos_key"]
        access_url = image_service.cos_storage.generate_presigned_url(cos_key)
        
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            "图片上传成功",
            extra_data={
                "cos_key": cos_key,
                "filename": file.filename,
                "file_size": file.size,
                "upload_time": upload_time
            },
            user_id=current_user.id,
            operation="image_upload_success"
        )
        
        return ImageUploadResponse(
            success=True,
            image_url=access_url,
            cos_key=cos_key,
            message="图片上传成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "图片上传系统错误",
            extra_data={
                "filename": file.filename,
                "upload_time": upload_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            operation="image_upload_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"图片上传失败: {str(e)}",
                error_code=ErrorCode.IMAGE_UPLOAD_FAILED,
                error_details={
                    "filename": file.filename,
                    "upload_time": upload_time
                }
            ).model_dump()
        )


@router.post(
    "/user",
    response_model=ImageUploadResponse,
    summary="用户上传图片",
    description="用户上传图片 - 创建数据库记录并上传到COS"
)
async def user_upload_image(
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
        
        # 读取文件内容
        content = await file.read()
        
        # 创建图片服务实例
        image_service = GeneratedImageService(db)
        
        # 上传到COS
        upload_result = await image_service.cos_storage.upload_image(
            image_data=content,
            user_id=str(current_user.id),
            prompt=description or f"uploaded_{file.filename}",
            model_name="user_upload",
            content_type=file.content_type or 'image/jpeg'
        )
        
        if not upload_result.get("success"):
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    message=f"图片上传到存储失败: {upload_result.get('error')}",
                    error_code=ErrorCode.COS_UPLOAD_FAILED,
                    error_details={"cos_error": upload_result.get("error")}
                ).model_dump()
            )
        
        # 创建数据库记录
        cos_key = upload_result["cos_key"]
        cos_bucket = upload_result["cos_bucket"]
        cos_region = upload_result["cos_region"]
        
        # 生成访问URL
        access_url = image_service.cos_storage.generate_presigned_url(cos_key)
        
        # 创建图片记录
        create_data = ImageCreate(
            image_url=access_url,
            source_type="uploaded",
            cos_key=cos_key,
            cos_bucket=cos_bucket,
            cos_region=cos_region,
            file_size=file.size,
            mime_type=file.content_type or 'image/jpeg',
            original_filename=file.filename,
            description=description
        )
        
        # 保存到数据库
        from app.schemas.image_generation import GeneratedImageCreate
        legacy_create_data = GeneratedImageCreate(
            prompt=description or f"uploaded_{file.filename}",
            image_url=access_url,
            model_name="user_upload",
            cos_key=cos_key,
            cos_bucket=cos_bucket,
            cos_region=cos_region,
            file_size=file.size,
            mime_type=file.content_type or 'image/jpeg'
        )
        
        image_response = await image_service.create_generated_image(legacy_create_data, current_user.id)
        
        upload_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            "用户图片上传成功",
            extra_data={
                "image_id": image_response.id,
                "cos_key": cos_key,
                "filename": file.filename,
                "file_size": file.size,
                "upload_time": upload_time
            },
            user_id=current_user.id,
            operation="user_image_upload_success"
        )
        
        return ImageUploadResponse(
            success=True,
            image_id=image_response.id,
            image_url=access_url,
            cos_key=cos_key,
            message="图片上传成功并已保存"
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
        image_service = GeneratedImageService(db)
        
        # 生成COS对象键
        cos_key = f"images/{current_user.id}/{datetime.now().strftime('%Y/%m/%d')}/{request.filename}"
        
        # 生成预签名上传URL
        expires_in = 3600  # 1小时
        upload_url = image_service.cos_storage.generate_presigned_url(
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
