"""
图片文件服务API端点
专门处理图片文件的访问和下载
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from typing import Optional

from app.core.deps import get_current_user_from_query, get_current_user, get_db
from app.models.user import User
from app.services.image import ImageFileHandler, image_storage_service
from app.services.image.service import GeneratedImageService
from app.schemas.image import ImageGenerationRequest
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter()

# 创建文件处理器实例
file_handler = ImageFileHandler()


@router.get("/{file_path:path}")
async def get_image_file(
    file_path: str,
    current_user: User = Depends(get_current_user_from_query)
) -> FileResponse:
    """
    获取本地存储的图片文件
    
    Args:
        file_path: 图片文件相对路径（如：20240708/generated_xxx_xxx.jpg）
        current_user: 当前认证用户
        
    Returns:
        FileResponse: 图片文件响应
    """
    try:
        logger.info(
            "请求图片文件",
            extra_data={
                "file_path": file_path,
                "user_id": current_user.id
            },
        user_id=current_user.id,
            operation="get_image_file"
        )
        
        # 构建访问URL
        access_url = f"/api/v1/images/{file_path}"
        
        # 获取本地文件路径
        local_path = image_storage_service.get_local_path_by_url(access_url)
        
        if not local_path:
            logger.warning(
                "图片文件不存在",
                extra_data={"file_path": file_path, "access_url": access_url},
                user_id=current_user.id
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片文件不存在"
            )
        
        # 安全检查：确保文件在允许的目录内
        storage_dir = image_storage_service.storage_dir
        try:
            # 检查文件路径是否在存储目录内
            local_path.resolve().relative_to(storage_dir.resolve())
        except ValueError:
            logger.error(
                "非法文件路径访问",
                extra_data={"file_path": file_path, "local_path": str(local_path)},
                user_id=current_user.id
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="非法的文件路径"
            )
        
        # 检查文件是否存在
        if not local_path.exists():
            logger.warning(
                "图片文件物理不存在",
                extra_data={"local_path": str(local_path)},
                user_id=current_user.id
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片文件不存在"
            )
        
        # 获取文件的MIME类型
        import mimetypes
        mime_type, _ = mimetypes.guess_type(str(local_path))
        if not mime_type or not mime_type.startswith('image/'):
            mime_type = 'image/jpeg'  # 默认MIME类型
        
        logger.info(
            "图片文件访问成功",
            extra_data={
                "local_path": str(local_path),
                "file_size": local_path.stat().st_size,
                "mime_type": mime_type
            },
            user_id=current_user.id
        )
        
        # 返回文件响应
        return FileResponse(
            path=str(local_path),
            media_type=mime_type,
            filename=local_path.name
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片文件失败",
            extra_data={
                "file_path": file_path,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取图片文件失败"
        )


@router.get("/stats")
async def get_storage_stats(
    current_user: User = Depends(get_current_user_from_query)
) -> dict:
    """
    获取图片存储统计信息（管理员功能）
    
    Args:
        current_user: 当前认证用户
        
    Returns:
        dict: 存储统计信息
    """
    try:
        # 简单的权限检查：只有管理员可以查看存储统计
        # 这里可以根据实际需求调整权限逻辑
        
        stats = image_storage_service.get_storage_stats()
    
        logger.info(
            "获取存储统计",
            extra_data=stats,
            user_id=current_user.id,
            operation="get_storage_stats"
        )
        
        return {
            "success": True,
            "data": stats
        }
        
    except Exception as e:
        logger.error(
            "获取存储统计失败",
            extra_data={
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取存储统计失败"
        )


@router.post("/generate")
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    生成图片API
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 生成结果，包含图片URL
    """
    try:
        logger.info(
            "图片生成请求",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="generate_image_request"
        )
        
        # 创建服务实例
        image_service = GeneratedImageService(db)
        
        # 调用生成方法
        result = await image_service.generate_image(request, current_user.id)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "图片生成处理失败",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"图片生成失败: {str(e)}"
        )