"""
图片生成API端点
专门处理图片生成相关的操作
采用薄路由、重服务的架构设计
"""

from fastapi import APIRouter, Depends, Request

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.services.image.generation_handler import ImageGenerationHandler
from app.schemas.image_generation import ImageGenerationRequest, ImageGenerationResponse
from app.schemas.common import StandardResponse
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
    智能生成图片
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        req: FastAPI请求对象
        
    Returns:
        ImageGenerationResponse: 生成结果
    """
    # 使用业务处理器处理生成逻辑
    handler = ImageGenerationHandler(db)
    return await handler.handle_generate_image(request, str(current_user.id), req)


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
    直接生成图片
    
    Args:
        request: 图片生成请求
        current_user: 当前认证用户
        db: 数据库会话
        req: FastAPI请求对象
        
    Returns:
        ImageGenerationResponse: 生成结果
    """
    # 使用业务处理器处理直接生成逻辑
    handler = ImageGenerationHandler(db)
    return await handler.handle_generate_image_direct(request, str(current_user.id), req)


@router.get(
    "/models",
    summary="获取可用的生成模型",
    description="返回当前系统支持的所有图片生成模型列表"
)
async def get_available_models(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    req: Request = None
) -> StandardResponse:
    """
    获取可用的图片生成模型列表
    
    Args:
        current_user: 当前认证用户
        db: 数据库会话
        req: FastAPI请求对象
        
    Returns:
        StandardResponse: 包含可用模型的响应
    """
    # 使用业务处理器处理模型获取逻辑
    handler = ImageGenerationHandler(db)
    models_data = await handler.handle_get_available_models(str(current_user.id), req)
    
    return StandardResponse(
        status="success",
        message=f"成功获取 {models_data['total']} 个可用模型",
        data=models_data
    )