"""
生成图片管理API接口
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.generated_image import (
    GeneratedImageCreate,
    GeneratedImageResponse,
    GeneratedImageListResponse,
    ImageGenerationRequest
)
from app.services.generated_image import GeneratedImageService
from app.utils.logging_utils import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("/", response_model=GeneratedImageListResponse)
async def get_images(
    skip: int = Query(0, ge=0, description="跳过的图片数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的图片数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的生成图片列表"""
    logger.info(f"获取用户图片列表: user_id={current_user.id}, skip={skip}, limit={limit}")
    
    service = GeneratedImageService(db)
    result = await service.get_user_images(
        user_id=current_user.id,
        skip=skip,
        limit=limit
    )
    
    logger.info(f"成功获取图片列表: total={result.total}, count={len(result.images)}")
    return result


@router.post("/", response_model=GeneratedImageResponse, status_code=201)
async def create_image_record(
    image_data: GeneratedImageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建生成图片记录"""
    logger.info(f"创建图片记录: user_id={current_user.id}, prompt={image_data.prompt[:50]}...")
    
    service = GeneratedImageService(db)
    image = await service.create_generated_image(image_data, current_user.id)
    
    logger.info(f"成功创建图片记录: image_id={image.id}")
    return image


@router.get("/{image_id}", response_model=GeneratedImageResponse)
async def get_image(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取生成图片详情"""
    logger.info(f"获取图片详情: image_id={image_id}, user_id={current_user.id}")
    
    service = GeneratedImageService(db)
    image = await service.get_image_by_id(image_id, current_user.id)
    
    logger.info(f"成功获取图片详情: image_id={image.id}")
    return image


@router.delete("/{image_id}", status_code=204)
async def delete_image(
    image_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除生成图片"""
    logger.info(f"删除图片: image_id={image_id}, user_id={current_user.id}")
    
    service = GeneratedImageService(db)
    await service.delete_image(image_id, current_user.id)
    
    logger.info(f"成功删除图片: image_id={image_id}")


@router.post("/generate", response_model=GeneratedImageResponse)
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """生成图片（集成AI生成功能）"""
    logger.info(f"生成图片: user_id={current_user.id}, prompt={request.prompt[:50]}...")
    
    service = GeneratedImageService(db)
    image = await service.generate_image(request, current_user.id)
    
    logger.info(f"成功生成图片: image_id={image.id}")
    return image


@router.get("/models/{model_name}/images", response_model=GeneratedImageListResponse)
async def get_images_by_model(
    model_name: str,
    skip: int = Query(0, ge=0, description="跳过的图片数量"),
    limit: int = Query(10, ge=1, le=100, description="返回的图片数量"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """根据模型名称获取图片列表"""
    logger.info(f"根据模型获取图片列表: model={model_name}, user_id={current_user.id}")
    
    service = GeneratedImageService(db)
    result = await service.get_images_by_model(
        model_name=model_name,
        skip=skip,
        limit=limit
    )
    
    logger.info(f"成功获取模型图片列表: total={result.total}, count={len(result.images)}")
    return result


@router.get("/stats/count")
async def get_image_count(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户生成图片统计"""
    logger.info(f"获取图片统计: user_id={current_user.id}")
    
    service = GeneratedImageService(db)
    count = await service.get_user_image_count(current_user.id)
    
    logger.info(f"成功获取图片统计: count={count}")
    return {"total_images": count} 