"""
图片生成API端点
专门处理图片生成相关的操作
"""

from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from datetime import datetime

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.generation_service import ImageGenerationService
from app.schemas.image_generation import (
    ImageGenerationRequest, 
    ImageGenerationResponse
)
from app.schemas.common import StandardResponse, ErrorCode, ErrorResponse
from app.core.logging import get_logger
from sqlalchemy.ext.asyncio import AsyncSession

logger = get_logger(__name__)

router = APIRouter(prefix="/generate", tags=["Image Generation"])


@router.post(
    "/",
    response_model=ImageGenerationResponse,
    summary="智能生成图片",
    description="生成图片，首先进行智能搜索，如果找到相似图片则直接返回"
)
async def generate_image(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageGenerationResponse:
    """
    智能生成图片 - 集成COS智能检索和存储
    
    功能流程：
    1. 根据提示词进行智能搜索
    2. 如果找到相似图片，直接返回
    3. 否则调用AI模型生成新图片
    4. 将生成的图片上传到COS并保存到数据库
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageGenerationResponse: 生成结果，包含COS预签名URL或本地URL
        
    Raises:
        HTTPException: 当生成失败时抛出异常
    """
    start_time = datetime.now()
    
    try:
        logger.info(
            "图片生成请求",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "user_id": current_user.id,
                "size": getattr(request, 'size', None),
                "quality": getattr(request, 'quality', None)
            },
            user_id=current_user.id,
            operation="generate_image_request"
        )
        
        # 创建服务实例
        image_service = ImageGenerationService(db)
        
        # 调用生成方法（含 COS 智能检索）
        result = await image_service.generate_image(request, current_user.id)
        
        generation_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            "图片生成成功",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "generation_time": generation_time,
                "reused": getattr(result, 'reused', False)
            },
            user_id=current_user.id,
            operation="generate_image_success"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        generation_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "图片生成处理失败",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "generation_time": generation_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"图片生成失败: {str(e)}",
                error_code=ErrorCode.IMAGE_GENERATION_FAILED,
                error_details={
                    "prompt": request.prompt[:100],
                    "model": request.model_name,
                    "generation_time": generation_time
                }
            ).model_dump()
        )


@router.post(
    "/direct",
    response_model=ImageGenerationResponse,
    summary="直接生成图片",
    description="直接生成图片，跳过智能搜索步骤"
)
async def generate_image_direct(
    request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ImageGenerationResponse:
    """
    直接生成图片API - 不进行COS智能检索，直接调用模型生成
    
    功能流程：
    1. 直接调用AI模型生成图片
    2. 将生成的图片上传到COS
    3. 保存图片信息到数据库
    
    Args:
        request: 直接生成请求
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        ImageGenerationResponse: 生成结果，直接返回模型生成的图片URL
        
    Raises:
        HTTPException: 当生成失败时抛出异常
    """
    start_time = datetime.now()
    
    try:
        logger.info(
            "直接图片生成请求",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "user_id": current_user.id,
                "skip_search": getattr(request, 'skip_search', True)
            },
            user_id=current_user.id,
            operation="generate_image_direct_request"
        )
        
        # 创建服务实例
        image_service = ImageGenerationService(db)
        
        # 调用直接生成方法（不含 COS 智能检索）
        result = await image_service.generate_image_direct(request, current_user.id)
        
        generation_time = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            "直接图片生成成功",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "generation_time": generation_time
            },
            user_id=current_user.id,
            operation="generate_image_direct_success"
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        generation_time = (datetime.now() - start_time).total_seconds()
        
        logger.error(
            "直接图片生成处理失败",
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "generation_time": generation_time,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"直接图片生成失败: {str(e)}",
                error_code=ErrorCode.IMAGE_GENERATION_FAILED,
                error_details={
                    "prompt": request.prompt[:100],
                    "model": request.model_name,
                    "generation_time": generation_time,
                    "direct_mode": True
                }
            ).model_dump()
        )


@router.get(
    "/models",
    summary="获取可用的生成模型",
    description="返回当前系统支持的所有图片生成模型列表"
)
async def get_available_models(
    current_user: User = Depends(get_current_user)
) -> StandardResponse:
    """
    获取可用的图片生成模型列表
    
    Args:
        current_user: 当前认证用户
        
    Returns:
        StandardResponse: 包含模型列表的响应
    """
    try:
        logger.info(
            "获取可用模型请求",
            extra_data={"user_id": current_user.id},
            user_id=current_user.id,
            operation="get_available_models"
        )
        
        # TODO: 从配置或模型服务中获取可用模型
        available_models = [
            {
                "id": "dall-e-3",
                "name": "DALL-E 3",
                "description": "OpenAI的最新图片生成模型",
                "supported_sizes": ["1024x1024", "1792x1024", "1024x1792"],
                "max_prompt_length": 4000,
                "quality_options": ["standard", "hd"]
            },
            {
                "id": "dall-e-2",
                "name": "DALL-E 2",
                "description": "OpenAI的上一代图片生成模型",
                "supported_sizes": ["256x256", "512x512", "1024x1024"],
                "max_prompt_length": 1000,
                "quality_options": ["standard"]
            }
        ]
        
        logger.info(
            "获取可用模型成功",
            extra_data={
                "model_count": len(available_models),
                "models": [model["id"] for model in available_models]
            },
            user_id=current_user.id,
            operation="get_available_models_success"
        )
        
        return StandardResponse(
            status="success",
            message=f"成功获取 {len(available_models)} 个可用模型",
            data={
                "models": available_models,
                "total": len(available_models)
            }
        )
        
    except Exception as e:
        logger.error(
            "获取可用模型失败",
            extra_data={
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取可用模型失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR
            ).model_dump()
        )
