"""
流式生成业务处理器
处理流式生成相关的业务逻辑，提供统一的错误处理和日志记录
"""

from typing import AsyncGenerator, Dict, Any
from fastapi import HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.stream.presentation_stream_service import PresentationStreamService
from app.utils.logger_helper import LoggerHelper
from app.utils.error_handler import ErrorHandler
from app.schemas.presentation import PresentationGenerationRequest


class StreamGenerationHandler:
    """流式生成业务处理器"""

    def __init__(self, db: AsyncSession):
        """
        初始化处理器

        Args:
            db: 数据库会话
        """
        self.db = db
        self.stream_service = PresentationStreamService(db)

    async def handle_stream_generation(
        self,
        request: PresentationGenerationRequest,
        user_id: str,
        req: Request = None
    ) -> AsyncGenerator[str, None]:
        """
        处理流式生成演示文稿请求

        Args:
            request: 演示文稿生成请求
            user_id: 用户ID
            req: FastAPI请求对象

        Returns:
            AsyncGenerator[str, None]: SSE事件生成器
        """
        start_time = LoggerHelper.log_api_request(
            operation="流式演示文稿生成",
            user_id=user_id,
            request=req,
            extra_data={
                "title": request.title[:50] if request.title else "Untitled",
                "slide_count": request.slide_count,
                "model": getattr(request, 'model', None)
            }
        )

        try:
            # 阶段1: 内容生成
            LoggerHelper.log_user_action(
                action="开始内容生成",
                user_id=user_id,
                details={
                    "title": request.title[:50] if request.title else "Untitled",
                    "slide_count": request.slide_count,
                    "model": getattr(request, 'model', None)
                },
                request=req
            )

            async for event in self.stream_service.generate_content(request, user_id):
                yield f"data: {event}\n\n"

            # 阶段2: 图片生成
            LoggerHelper.log_user_action(
                action="开始图片生成",
                user_id=user_id,
                details={
                    "request_id": request.request_id or "default_request_id"
                },
                request=req
            )

            async for event in self.stream_service.generate_images(request, user_id):
                yield f"data: {event}\n\n"

            # 阶段3: 完成处理
            complete_event = {
                "event": "complete",
                "data": {
                    "presentation_id": "temp_presentation_id",
                    "total_slides": request.slide_count,
                    "generated_slides": request.slide_count,
                    "request_id": request.request_id or "default_request_id"
                }
            }
            yield f"data: {complete_event}\n\n"

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="流式演示文稿生成",
                start_time=start_time,
                user_id=user_id,
                request=req,
                result_data={
                    "total_slides": request.slide_count,
                    "request_id": request.request_id or "default_request_id"
                }
            )

        except HTTPException:
            raise
        except Exception as e:
            # 记录API错误
            LoggerHelper.log_api_error(
                operation="流式演示文稿生成",
                error=e,
                start_time=start_time,
                user_id=user_id,
                request=req,
                extra_data={
                    "title": request.title[:50] if request.title else "Untitled",
                    "slide_count": request.slide_count,
                    "model": getattr(request, 'model', None)
                }
            )

            # 发送错误事件
            error_event = {
                "event": "error",
                "data": {
                    "error": f"生成失败: {str(e)}",
                    "request_id": request.request_id or "default_request_id",
                    "code": "GENERATION_ERROR"
                }
            }
            yield f"data: {error_event}\n\n"

            # 重新抛出异常以便上层处理
            raise ErrorHandler.handle_generation_error(
                error=e,
                operation="流式演示文稿生成",
                user_id=user_id,
                extra_data={
                    "title": request.title[:50] if request.title else "Untitled",
                    "slide_count": request.slide_count,
                    "model": getattr(request, 'model', None)
                },
                start_time=start_time
            )

