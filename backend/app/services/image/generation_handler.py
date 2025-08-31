"""
图片生成业务处理器
处理图片生成相关的业务逻辑，提供统一的错误处理和日志记录
"""

from typing import Dict, Any
from datetime import datetime
from fastapi import HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.image.generation_service import ImageGenerationService
from app.utils.logger_helper import LoggerHelper
from app.utils.error_handler import ErrorHandler
from app.schemas.image_generation import ImageGenerationRequest, ImageGenerationResponse
from app.schemas.common import StandardResponse, ErrorResponse, ErrorCode
from app.core.logging import get_logger

logger = get_logger(__name__)


class ImageGenerationHandler:
    """图片生成业务处理器"""

    def __init__(self, db: AsyncSession):
        """
        初始化处理器

        Args:
            db: 数据库会话
        """
        self.db = db
        self.generation_service = ImageGenerationService(db)

    async def handle_generate_image(
        self,
        request: ImageGenerationRequest,
        user_id: str,
        req: Request = None
    ) -> ImageGenerationResponse:
        """
        处理智能生成图片请求

        Args:
            request: 图片生成请求
            user_id: 用户ID
            req: FastAPI请求对象

        Returns:
            ImageGenerationResponse: 生成结果
        """
        start_time = LoggerHelper.log_api_request(
            operation="智能图片生成",
            user_id=user_id,
            request=req,
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "size": getattr(request, 'size', None),
                "quality": getattr(request, 'quality', None)
            }
        )

        try:
            # 调用生成方法（含 COS 智能检索）
            result = await self.generation_service.generate_image(request, user_id)

            # 记录用户行为
            LoggerHelper.log_user_action(
                action="生成图片",
                user_id=user_id,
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
                user_id=user_id,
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
                user_id=user_id,
                request=req,
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
                }
            )

            raise ErrorHandler.handle_upload_error(
                error=e,
                operation="图片生成",
                user_id=user_id,
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name
                },
                start_time=start_time
            )

    async def handle_generate_image_direct(
        self,
        request: ImageGenerationRequest,
        user_id: str,
        req: Request = None
    ) -> ImageGenerationResponse:
        """
        处理直接生成图片请求

        Args:
            request: 图片生成请求
            user_id: 用户ID
            req: FastAPI请求对象

        Returns:
            ImageGenerationResponse: 生成结果
        """
        start_time = LoggerHelper.log_api_request(
            operation="直接图片生成",
            user_id=user_id,
            request=req,
            extra_data={
                "prompt": request.prompt[:100],
                "model": request.model_name,
                "skip_search": getattr(request, 'skip_search', True)
            }
        )

        try:
            # 调用直接生成方法（不含 COS 智能检索）
            result = await self.generation_service.generate_image_direct(request, user_id)

            # 记录用户行为
            LoggerHelper.log_user_action(
                action="直接生成图片",
                user_id=user_id,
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
                user_id=user_id,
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
                user_id=user_id,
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
                user_id=user_id,
                extra_data={
                    "prompt": request.prompt[:100],
                    "model": request.model_name,
                    "direct_mode": True
                },
                start_time=start_time
            )

    async def handle_get_available_models(
        self,
        user_id: str,
        req: Request = None
    ) -> Dict[str, Any]:
        """
        处理获取可用模型请求

        Args:
            user_id: 用户ID
            req: FastAPI请求对象

        Returns:
            Dict[str, Any]: 可用模型信息
        """
        start_time = LoggerHelper.log_api_request(
            operation="获取可用模型",
            user_id=user_id,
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
                user_id=user_id,
                details={"model_count": len(available_models)},
                request=req
            )

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="获取可用模型",
                start_time=start_time,
                user_id=user_id,
                request=req,
                result_data={
                    "model_count": len(available_models),
                    "models": [model["id"] for model in available_models]
                }
            )

            return {
                "models": available_models,
                "total": len(available_models)
            }

        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="获取可用模型",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=req
            )

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=ErrorResponse(
                    message=f"获取可用模型失败: {str(e)}",
                    error_code=ErrorCode.INTERNAL_ERROR
                ).model_dump()
            )