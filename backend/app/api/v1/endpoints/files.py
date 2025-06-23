"""
文件上传API接口
"""

import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile

from app.core.config import settings
from app.core.deps import get_current_user
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import FileUploadResponse
router = APIRouter()
logger = get_logger(__name__)


@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
) -> FileUploadResponse:
    """上传文件"""
    
    logger.info(
        message="文件上传请求",
        extra_data={
            "filename": file.filename,
            "content_type": file.content_type,
            "file_size": file.size
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="file_upload_start"
    )
    
    # 检查文件是否为空
    if file.size == 0:
        logger.warning(
            message="文件上传失败 - 文件为空",
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="file_upload_empty"
        )
        raise HTTPException(status_code=400, detail="文件不能为空")
    
    # 检查文件大小
    if file.size > settings.max_upload_size:
        logger.warning(
            message="文件上传失败 - 文件过大",
            extra_data={
                "file_size": file.size,
                "max_size": settings.max_upload_size,
                "filename": file.filename
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="file_upload_too_large"
        )
        raise HTTPException(status_code=413, detail="文件过大")
    
    # 检查文件类型
    if file.content_type:
        file_extension = file.filename.split(".")[-1].lower() if file.filename else ""
        allowed_extensions = settings.allowed_extensions
        
        if file_extension not in allowed_extensions:
            logger.warning(
                message="文件上传失败 - 不支持的文件类型",
                extra_data={
                    "file_extension": file_extension,
                    "allowed_extensions": allowed_extensions,
                    "filename": file.filename
                },
                user_id=str(current_user.id),
                request_id=getattr(request.state, "request_id", None),
                operation="file_upload_invalid_type"
            )
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型。支持的类型: {', '.join(allowed_extensions)}"
            )
    
    try:
        # 生成唯一文件名
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split(".")[-1] if file.filename else "bin"
        unique_filename = f"{file_id}.{file_extension}"
        
        # 确保上传目录存在
        os.makedirs(settings.upload_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(settings.upload_dir, unique_filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # 构建文件URL
        file_url = f"/uploads/{unique_filename}"
        upload_timestamp = datetime.now(timezone.utc).replace(tzinfo=None)
        
        # 记录文件上传成功
        file_info = {
            "file_id": file_id,
            "original_filename": file.filename,
            "stored_filename": unique_filename,
            "file_size": file.size,
            "content_type": file.content_type,
            "file_url": file_url
        }
        
        logger.file_operation(
            operation="文件上传成功",
            file_info=file_info,
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None)
        )
        
        logger.info(
            message="文件上传成功",
            extra_data=file_info,
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="file_upload_success"
        )
        
        return FileUploadResponse(
            file_id=file_id,
            file_url=file_url,
            file_name=file.filename,
            file_size=file.size,
            mime_type=file.content_type,
            scan_status="clean",
            upload_timestamp=upload_timestamp
        )
        
    except Exception as e:
        logger.error(
            message="文件上传系统错误",
            extra_data={"filename": file.filename},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="file_upload_error",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"文件上传失败: {str(e)}") from e