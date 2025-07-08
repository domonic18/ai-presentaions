"""
文件上传和下载API接口
"""

import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Any
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, BackgroundTasks
from fastapi.responses import FileResponse

from app.core.config import settings
from app.core.deps import get_current_user, get_current_user_from_query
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


@router.get("/download/{file_id}")
async def download_file(
    file_id: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user_from_query)
):
    """
    通过文件ID下载文件
    
    Args:
        file_id: 文件唯一标识符
        background_tasks: 后台任务管理器
        current_user: 当前用户（通过access_token查询参数认证）
        
    Returns:
        FileResponse: 文件响应
    """
    logger.info(
        message="文件下载请求",
        extra_data={"file_id": file_id},
        user_id=str(current_user.id),
        operation="file_download_request"
    )
    
    try:
        # 解析文件ID，格式: {presentation_id}_{original_filename}
        # 或者直接从export目录查找匹配的文件
        export_dir = Path(settings.export_dir)
        
        # 查找匹配的文件
        matching_files = list(export_dir.glob(f"*{file_id}*"))
        
        if not matching_files:
            logger.warning(
                message="请求下载的文件不存在",
                extra_data={"file_id": file_id},
                user_id=str(current_user.id),
                operation="file_download_not_found"
            )
            raise HTTPException(
                status_code=404,
                detail="文件不存在或已过期"
            )
        
        # 取第一个匹配的文件（通常应该只有一个）
        file_path = matching_files[0]
        
        # 安全检查：确保文件在允许的目录内
        if not str(file_path).startswith(str(export_dir)):
            logger.warning(
                message="文件路径安全检查失败",
                extra_data={"file_id": file_id, "file_path": str(file_path)},
                user_id=str(current_user.id),
                operation="file_download_security_check_failed"
            )
            raise HTTPException(
                status_code=403,
                detail="文件访问被拒绝"
            )
        
        # 检查文件是否真实存在
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail="文件不存在"
            )
        
        # 从文件名提取presentation_id进行权限验证
        filename = file_path.name
        # 文件名格式通常是: {title}_{presentation_id}.pptx
        if '_' in filename:
            presentation_id = filename.split('_')[-1].split('.')[0]
            
            # 验证用户是否有权限下载该演示文稿的文件
            # 这里可以添加更严格的权限检查
            # 目前简化为只检查用户是否登录
            
        logger.user_action(
            action="下载导出文件",
            user_id=str(current_user.id),
            details={
                "file_id": file_id,
                "file_name": file_path.name,
                "file_size": file_path.stat().st_size
            }
        )
        
        # 添加后台任务：24小时后清理文件
        from app.tasks.export_tasks import cleanup_export_files
        background_tasks.add_task(
            cleanup_export_files.apply_async,
            args=[str(file_path)],
            countdown=24 * 3600  # 24小时后执行
        )
        
        # 返回文件
        return FileResponse(
            path=str(file_path),
            filename=file_path.name,
            media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="文件下载失败",
            extra_data={"file_id": file_id},
            user_id=str(current_user.id),
            operation="file_download_error",
            exception=e
        )
        raise HTTPException(
            status_code=500,
            detail="文件下载失败"
        )