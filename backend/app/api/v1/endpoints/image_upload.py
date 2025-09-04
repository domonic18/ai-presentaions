"""
图片上传API端点 - 重构版本
专门处理用户图片上传相关的操作
采用薄路由、重服务的架构设计
"""

from fastapi import APIRouter, Depends, File, UploadFile, Form
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.upload_service import ImageUploadService
from app.services.image.upload_handler import ImageUploadHandler
from app.utils.error_handler import ErrorHandler
from app.schemas.image_upload import (
    ImageUploadResponse,
    PresignedUrlRequest,
    PresignedUrlResponse,
    BatchUploadResponse
)
from app.schemas.common import StandardResponse, SuccessResponse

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
    """
    # 使用业务处理器处理上传逻辑
    handler = ImageUploadHandler(db)
    upload_result = await handler.handle_single_upload(
        file=file,
        user_id=str(current_user.id),
        description=description
    )
    
    # 返回标准化响应
    return ImageUploadResponse(
        success=upload_result["success"],
        image_id=upload_result["image_id"],
        image_url=upload_result["url"],
        cos_key=upload_result.get("cos_key", ""),
        message=upload_result["message"]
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
    """
    try:
        # 直接使用现有的图片服务
        image_service = ImageUploadService(db)
        
        # 生成预签名URL
        presigned_result = await image_service.generate_presigned_upload_url_with_metadata(
            filename=request.filename,
            content_type=request.content_type,
            user_id=str(current_user.id)
        )
        
        if not presigned_result["success"]:
            raise ErrorHandler.handle_service_error(
                service_result=presigned_result,
                operation="预签名URL生成"
            )
        
        return PresignedUrlResponse(
            success=presigned_result["success"],
            upload_url=presigned_result["upload_url"],
            cos_key=presigned_result["cos_key"],
            access_url=presigned_result["access_url"],
            expires_in=presigned_result["expires_in"],
            message=presigned_result["message"]
        )
        
    except Exception as e:
        raise ErrorHandler.handle_upload_error(
            error=e,
            operation="预签名URL生成",
            user_id=str(current_user.id),
            extra_data={"filename": request.filename}
        )


@router.post(
    "/batch",
    response_model=StandardResponse,
    summary="批量上传图片",
    description="批量上传多张图片，支持并发处理和详细的错误报告"
)
async def batch_upload_images(
    files: List[UploadFile],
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
    """
    # 使用业务处理器处理批量上传逻辑
    handler = ImageUploadHandler(db)
    batch_result = await handler.handle_batch_upload(
        files=files,
        user_id=str(current_user.id)
    )
    
    # 构建批量上传响应
    batch_response = BatchUploadResponse(
        success=batch_result["summary"]["failed"] == 0,  # 所有文件都成功才算成功
        message=f"批量上传处理完成，成功: {batch_result['summary']['successful']}，失败: {batch_result['summary']['failed']}",
        total_files=batch_result["summary"]["total"],
        successful_uploads=batch_result["summary"]["successful"],
        failed_uploads=batch_result["summary"]["failed"],
        results=batch_result["successful_uploads"] + batch_result["failed_uploads"]
    )
    
    # 返回标准响应
    return SuccessResponse(
        message=batch_response.message,
        data=batch_response.model_dump()
    )