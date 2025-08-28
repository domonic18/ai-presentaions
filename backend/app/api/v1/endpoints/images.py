"""
图片文件服务API端点
专门处理图片文件的COS存储管理
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, File, UploadFile, Form
from typing import Optional
from datetime import datetime, timedelta

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.service import GeneratedImageService
from app.schemas.image import ImageGenerationRequest, ImageGenerationResponse
from app.core.config import settings
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter()


@router.get("/")
async def list_images(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回的记录数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    获取用户的图片列表
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数（1-100）
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 包含图片列表和分页信息的响应
    """
    try:
        logger.info(
            "获取图片列表请求",
            extra_data={
                "skip": skip,
                "limit": limit,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="list_images_request"
        )
        
        # 创建服务实例
        image_service = GeneratedImageService(db)
        
        # 获取图片列表
        result = await image_service.list_generated_images(
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        
        logger.info(
            "获取图片列表成功",
            extra_data={
                "total": result.total,
                "returned": len(result.items),
                "skip": skip,
                "limit": limit
            },
            user_id=current_user.id,
            operation="list_images_success"
        )
        
        response_data = {
            "success": True,
            "data": result.model_dump(),
            "message": f"成功获取 {len(result.items)} 张图片"
        }
        
        logger.debug(
            "图片列表响应数据",
            extra_data={
                "total_items": len(result.items),
                "response_structure": str(response_data["data"].keys()) if response_data["data"] else "empty"
            },
            user_id=current_user.id,
            operation="list_images_response_debug"
        )
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片列表失败",
            extra_data={
                "skip": skip,
                "limit": limit,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取图片列表失败: {str(e)}"
        )


@router.get("/list")
async def list_images_via_list_endpoint(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(20, ge=1, le=100, description="返回的记录数"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> dict:
    """
    获取用户的图片列表 (通过/list端点)
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数（1-100）
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 包含图片列表和分页信息的响应
    """
    # 直接调用现有的列表函数
    return await list_images(skip, limit, current_user, db)


@router.post("/generate")
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageGenerationResponse:
    """
    生成图片API - 集成COS智能检索和存储
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageGenerationResponse: 生成结果，包含COS预签名URL或本地URL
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
        
        # 调用生成方法（含COS智能检索）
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


@router.post("/generate/direct")
async def generate_image_direct(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageGenerationResponse:
    """
    直接生成图片API - 不进行COS智能检索，直接调用模型生成
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageGenerationResponse: 生成结果，直接返回模型生成的图片URL
    """
    try:
        logger.info(
            "直接图片生成请求",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="generate_image_direct_request"
        )
        
        # 创建服务实例
        image_service = GeneratedImageService(db)
        
        # 调用直接生成方法（不含COS智能检索）
        result = await image_service.generate_image_direct(request, current_user.id)
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "直接图片生成处理失败",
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
            detail=f"直接图片生成失败: {str(e)}"
        )


@router.get("/{image_id}/url")
async def get_image_access_url(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    expires: int = Query(3600, ge=300, le=7200, description="URL有效期（秒）")
) -> dict:
    """
    获取图片访问URL（COS预签名URL或本地URL）
    
    Args:
        image_id: 图片ID
        current_user: 当前认证用户
        db: 数据库会话
        expires: URL有效期（秒，300-7200）
        
    Returns:
        dict: 包含图片访问URL的响应
    """
    try:
        logger.info(
            "请求图片访问URL",
            extra_data={
                "image_id": image_id,
                "expires": expires,
                "user_id": current_user.id
            },
            user_id=current_user.id,
            operation="get_image_access_url"
        )
        
        # 创建服务实例
        image_service = GeneratedImageService(db)
        
        # 获取图片信息
        image_response = await image_service.get_generated_image_by_id(image_id, current_user.id)
        if not image_response:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片不存在"
            )
        
        # 生成访问URL
        access_url = None
        storage_type = "local"
        expires_at = None
        
        if image_response.cos_key:
            # COS存储图片，生成预签名URL
            cos_service = image_service.cos_storage
            access_url = cos_service.generate_presigned_url(image_response.cos_key, expires=expires)
            storage_type = "cos"
            expires_at = datetime.now().replace(microsecond=0) + timedelta(seconds=expires)
        elif image_response.access_url:
            # 本地存储图片
            access_url = image_response.access_url
            storage_type = "local"
        else:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="图片文件不可访问"
            )
        
        result = {
            "success": True,
            "image_id": image_id,
            "url": access_url,
            "storage_type": storage_type,
            "expires_at": expires_at.isoformat() if expires_at else None,
            "cos_key": image_response.cos_key
        }
        
        logger.info(
            "生成图片访问URL成功",
            extra_data={
                "image_id": image_id,
                "storage_type": storage_type,
                "expires_at": expires_at.isoformat() if expires_at else None
            },
            user_id=current_user.id,
            operation="get_image_access_url_success"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "获取图片访问URL失败",
            extra_data={
                "image_id": image_id,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取图片访问URL失败: {str(e)}"
        )


@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    上传图片文件到COS对象存储
    
    Args:
        file: 上传的图片文件
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 上传结果，包含COS访问URL和元数据
    """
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
        
        # 检查文件是否为空
        if file.size == 0:
            logger.warning(
                "图片上传失败 - 文件为空",
                extra_data={"filename": file.filename},
                user_id=current_user.id,
                operation="image_upload_empty"
            )
            raise HTTPException(status_code=400, detail="图片文件不能为空")
        
        # 检查文件大小
        if file.size > settings.max_image_size:
            logger.warning(
                "图片上传失败 - 文件过大",
                extra_data={
                    "file_size": file.size,
                    "max_size": settings.max_image_size,
                    "filename": file.filename
                },
                user_id=current_user.id,
                operation="image_upload_too_large"
            )
            raise HTTPException(status_code=413, detail=f"图片文件过大，最大支持 {settings.max_image_size / 1024 / 1024}MB")
        
        # 检查文件类型
        if file.filename:
            file_extension = file.filename.split(".")[-1].lower()
            allowed_extensions = settings.image_formats
            
            if file_extension not in allowed_extensions:
                logger.warning(
                    "图片上传失败 - 不支持的文件类型",
                    extra_data={
                        "file_extension": file_extension,
                        "allowed_extensions": allowed_extensions,
                        "filename": file.filename
                    },
                    user_id=current_user.id,
                    operation="image_upload_invalid_type"
                )
                raise HTTPException(
                    status_code=400,
                    detail=f"不支持的图片格式。支持的格式: {', '.join(allowed_extensions)}"
                )
        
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
        
        logger.info(
            "图片上传成功",
            extra_data={
                "cos_key": cos_key,
                "filename": file.filename,
                "file_size": file.size,
                "access_url": access_url
            },
            user_id=current_user.id,
            operation="image_upload_success"
        )
        
        return {
            "success": True,
            "file_id": cos_key,  # 使用cos_key作为file_id
            "original_filename": file.filename,
            "cos_key": cos_key,
            "file_url": access_url,
            "file_size": file.size,
            "content_type": file.content_type,
            "message": "图片上传成功"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "图片上传系统错误",
            extra_data={"filename": file.filename},
            user_id=current_user.id,
            operation="image_upload_error",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"图片上传失败: {str(e)}") from e


@router.post("/user/upload")
async def user_upload_image(
    file: UploadFile = File(...),
    prompt: str = Form(None, description="图片描述或提示词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    用户上传图片 - 创建数据库记录并上传到COS
    
    Args:
        file: 上传的图片文件
        prompt: 图片描述或提示词
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        dict: 上传结果，包含图片ID和访问信息
    """
    try:
        logger.info(
            "用户图片上传请求",
            extra_data={
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": file.size,
                "user_id": current_user.id,
                "prompt": prompt
            },
            user_id=current_user.id,
            operation="user_image_upload_start"
        )
        
        # 检查文件是否为空
        if file.size == 0:
            logger.warning(
                "用户图片上传失败 - 文件为空",
                extra_data={"filename": file.filename},
                user_id=current_user.id,
                operation="user_image_upload_empty"
            )
            raise HTTPException(status_code=400, detail="图片文件不能为空")
        
        # 检查文件大小
        if file.size > settings.max_image_size:
            logger.warning(
                "用户图片上传失败 - 文件过大",
                extra_data={
                    "file_size": file.size,
                    "max_size": settings.max_image_size,
                    "filename": file.filename
                },
                user_id=current_user.id,
                operation="user_image_upload_too_large"
            )
            raise HTTPException(status_code=413, detail=f"图片文件过大，最大支持 {settings.max_image_size / 1024 / 1024}MB")
        
        # 检查文件类型
        if file.filename:
            file_extension = file.filename.split(".")[-1].lower()
            allowed_extensions = settings.image_formats
            
            if file_extension not in allowed_extensions:
                logger.warning(
                    "用户图片上传失败 - 不支持的文件类型",
                    extra_data={
                        "file_extension": file_extension,
                        "allowed_extensions": allowed_extensions,
                        "filename": file.filename
                    },
                    user_id=current_user.id,
                    operation="user_image_upload_invalid_type"
                )
                raise HTTPException(
                    status_code=400,
                    detail=f"不支持的图片格式。支持的格式: {', '.join(allowed_extensions)}"
                )
        
        # 读取文件内容
        content = await file.read()
        
        # 创建图片服务实例
        image_service = GeneratedImageService(db)
        
        # 上传到COS
        upload_result = await image_service.cos_storage.upload_image(
            image_data=content,
            user_id=str(current_user.id),
            prompt=prompt or f"uploaded_{file.filename}",
            model_name="user_upload",
            content_type=file.content_type or 'image/jpeg'
        )
        
        if not upload_result.get("success"):
            logger.error(
                "用户图片上传失败 - COS上传失败",
                extra_data={
                    "filename": file.filename,
                    "error": upload_result.get("error")
                },
                user_id=current_user.id,
                operation="user_image_upload_cos_failed"
            )
            raise HTTPException(
                status_code=500,
                detail=f"图片上传到存储失败: {upload_result.get('error')}"
            )
        
        # 创建数据库记录
        cos_key = upload_result["cos_key"]
        cos_bucket = upload_result["cos_bucket"]
        cos_region = upload_result["cos_region"]
        
        # 生成访问URL
        access_url = image_service.cos_storage.generate_presigned_url(cos_key)
        
        # 创建图片记录
        from app.schemas.image import GeneratedImageCreate
        create_data = GeneratedImageCreate(
            prompt=prompt or f"uploaded_{file.filename}",
            image_url=access_url,  # 使用预签名URL作为image_url
            model_name="user_upload",
            cos_key=cos_key,
            cos_bucket=cos_bucket,
            cos_region=cos_region,
            file_size=file.size,
            mime_type=file.content_type or 'image/jpeg'
        )
        
        # 保存到数据库
        image_response = await image_service.create_generated_image(create_data, current_user.id)
        
        logger.info(
            "用户图片上传成功",
            extra_data={
                "image_id": image_response.id,
                "cos_key": cos_key,
                "filename": file.filename,
                "file_size": file.size
            },
            user_id=current_user.id,
            operation="user_image_upload_success"
        )
        
        return {
            "success": True,
            "image_id": image_response.id,
            "original_filename": file.filename,
            "cos_key": cos_key,
            "file_url": access_url,
            "file_size": file.size,
            "content_type": file.content_type,
            "message": "图片上传成功并已保存"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            "用户图片上传系统错误",
            extra_data={"filename": file.filename},
            user_id=current_user.id,
            operation="user_image_upload_error",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"图片上传失败: {str(e)}") from e


# 本地文件下载端点已移除，图片现在通过COS对象存储管理