"""
图片生成API端点 - 优化日志版本
专门处理图片生成相关的操作
采用LoggerHelper统一日志管理
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.generation_service import ImageGenerationService
from app.utils.logger_helper import LoggerHelper
from app.utils.error_handler import ErrorHandler
from app.schemas.image_generation import (
    ImageGenerationRequest, 
    ImageGenerationResponse
)
from app.schemas.common import StandardResponse, ErrorCode, ErrorResponse
from sqlalchemy.ext.asyncio import AsyncSession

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
    db: AsyncSession = Depends(get_db),
    req: Request = None
) -> ImageGenerationResponse:
    """
    智能生成图片 - 集成COS智能检索和存储
    
    功能流程：
    1. 根据提示词进行智能搜索
    2. 如果找到相似图片，直接返回
    3. 否则调用AI模型生成新图片
    4. 将生成的图片上传到COS并保存到数据库
    """
    # 记录API请求开始
    start_time = LoggerHelper.log_api_request(
        operation="智能图片生成",
        user_id=str(current_user.id),
        request=req,
        extra_data={
            "prompt": request.prompt[:100],
            "model": request.model_name,
            "size": getattr(request, 'size', None),
            "quality": getattr(request, 'quality', None)
        }
    )
    
    try:
        # 创建服务实例
        image_service = ImageGenerationService(db)
        
        # 调用生成方法（含 COS 智能检索）
        result = await image_service.generate_image(request, current_user.id)
        
        # 记录用户行为
        LoggerHelper.log_user_action(
            action="生成图片",
            user_id=str(current_user.id),
            details={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "reused": getattr(result, 'reused', False)
            },
            request=req
        )
        
        # 记录API成功响应
        LoggerHelper.log_api_success(
            operation="智能图片生成",
            start_time=start_time,
            user_id=str(current_user.id),
            request=req,
            result_data={
                "reused": getattr(result, 'reused', False),
                "image_url": getattr(result, 'image_url', None)
            }
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        # 记录API错误
        LoggerHelper.log_api_error(
            operation="智能图片生成",
            error=e,
            start_time=start_time,
            user_id=str(current_user.id),
            request=req,
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name
            }
        )
        
        raise ErrorHandler.handle_upload_error(
            error=e,
            operation="图片生成",
            user_id=str(current_user.id),
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name
            },
            start_time=start_time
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
    db: AsyncSession = Depends(get_db),
    req: Request = None
) -> ImageGenerationResponse:
    """
    直接生成图片API - 不进行COS智能检索，直接调用模型生成
    
    功能流程：
    1. 直接调用AI模型生成图片
    2. 将生成的图片上传到COS
    3. 保存图片信息到数据库
    """
    # 记录API请求开始
    start_time = LoggerHelper.log_api_request(
        operation="直接图片生成",
        user_id=str(current_user.id),
        request=req,
        extra_data={
            "prompt": request.prompt[:100],
            "model": request.model_name,
            "skip_search": getattr(request, 'skip_search', True)
        }
    )
    
    try:
        # 创建服务实例
        image_service = ImageGenerationService(db)
        
        # 调用直接生成方法（不含 COS 智能检索）
        result = await image_service.generate_image_direct(request, current_user.id)
        
        # 记录用户行为
        LoggerHelper.log_user_action(
            action="直接生成图片",
            user_id=str(current_user.id),
            details={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "direct_mode": True
            },
            request=req
        )
        
        # 记录API成功响应
        LoggerHelper.log_api_success(
            operation="直接图片生成",
            start_time=start_time,
            user_id=str(current_user.id),
            request=req,
            result_data={
                "image_url": getattr(result, 'image_url', None),
                "direct_mode": True
            }
        )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        # 记录API错误
        LoggerHelper.log_api_error(
            operation="直接图片生成",
            error=e,
            start_time=start_time,
            user_id=str(current_user.id),
            request=req,
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "direct_mode": True
            }
        )
        
        raise ErrorHandler.handle_upload_error(
            error=e,
            operation="直接图片生成",
            user_id=str(current_user.id),
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "direct_mode": True
            },
            start_time=start_time
        )


@router.get(
    "/models",
    summary="获取可用的生成模型",
    description="返回当前系统支持的所有图片生成模型列表"
)
async def get_available_models(
    current_user: User = Depends(get_current_user),
    req: Request = None
) -> StandardResponse:
    """
    获取可用的图片生成模型列表
    """
    # 记录API请求开始
    start_time = LoggerHelper.log_api_request(
        operation="获取可用模型",
        user_id=str(current_user.id),
        request=req
    )
    
    try:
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
        
        # 记录用户行为
        LoggerHelper.log_user_action(
            action="查看可用模型",
            user_id=str(current_user.id),
            details={"model_count": len(available_models)},
            request=req
        )
        
        # 记录API成功响应
        LoggerHelper.log_api_success(
            operation="获取可用模型",
            start_time=start_time,
            user_id=str(current_user.id),
            request=req,
            result_data={
                "model_count": len(available_models),
                "models": [model["id"] for model in available_models]
            }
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
        # 记录API错误
        LoggerHelper.log_api_error(
            operation="获取可用模型",
            error=e,
            start_time=start_time,
            user_id=str(current_user.id),
            request=req
        )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(
                message=f"获取可用模型失败: {str(e)}",
                error_code=ErrorCode.INTERNAL_ERROR
            ).model_dump()
        )