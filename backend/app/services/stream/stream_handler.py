"""
流式生成业务处理器
处理流式生成相关的业务逻辑，提供统一的错误处理和日志记录
"""

from typing import AsyncGenerator, Dict, Any
from fastapi import HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.stream.stream_service import PresentationStreamService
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

        # 跟踪实际的request_id
        actual_request_id = request.request_id

        try:
            # 阶段1: 内容生成
            LoggerHelper.log_user_action(
                action="开始内容生成",
                user_id=user_id,
                details={
                    "title": request.title[:50] if request.title else "Untitled",
                    "slide_count": request.slide_count,
                    "model": getattr(request, 'model', None),
                    "request_id": actual_request_id or "pending"
                },
                request=req
            )

            async for event in self.stream_service.generate_content(request, user_id):
                # 从内容事件中提取实际的request_id
                if actual_request_id is None and 'request_id' in event:
                    try:
                        import json
                        event_data = json.loads(event) if isinstance(event, str) else event
                        if isinstance(event_data, dict) and 'data' in event_data and 'request_id' in event_data['data']:
                            actual_request_id = event_data['data']['request_id']
                    except:
                        pass
                yield f"data: {event}\n\n"

            # 如果没有获取到request_id，使用前端提供的或生成一个
            if actual_request_id is None:
                # 使用stream service中的state manager实例，确保状态一致性
                actual_request_id = self.stream_service.state_manager.create_generation_state(
                    request.request_id, request.slide_count, user_id
                )

            # 阶段2: 图片生成
            LoggerHelper.log_user_action(
                action="开始图片生成",
                user_id=user_id,
                details={
                    "request_id": actual_request_id
                },
                request=req
            )

            async for event in self.stream_service.generate_images(request, user_id):
                yield f"data: {event}\n\n"

            # 阶段3: 完成处理 - 创建演示文稿并组装最终数据
            presentation_id = await self._create_presentation_in_db(request, user_id)
            complete_event = await self.stream_service.complete_generation(presentation_id, actual_request_id)
            # 确保complete_event是JSON字符串
            import json
            complete_event_json = json.dumps(complete_event, ensure_ascii=False)
            yield f"data: {complete_event_json}\n\n"

            # 记录API成功响应
            LoggerHelper.log_api_success(
                operation="流式演示文稿生成",
                start_time=start_time,
                user_id=user_id,
                request=req,
                result_data={
                    "total_slides": request.slide_count,
                    "request_id": actual_request_id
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
                    "model": getattr(request, 'model', None),
                    "request_id": actual_request_id or "unknown"
                }
            )

            # 发送错误事件
            error_event = {
                "event": "error",
                "data": {
                    "error": f"生成失败: {str(e)}",
                    "request_id": actual_request_id or "unknown",
                    "code": "GENERATION_ERROR"
                }
            }
            # 确保error_event是JSON字符串
            import json
            error_event_json = json.dumps(error_event, ensure_ascii=False)
            yield f"data: {error_event_json}\n\n"

            # 重新抛出异常以便上层处理
            raise ErrorHandler.handle_generation_error(
                error=e,
                operation="流式演示文稿生成",
                user_id=user_id,
                extra_data={
                    "title": request.title[:50] if request.title else "Untitled",
                    "slide_count": request.slide_count,
                    "model": getattr(request, 'model', None),
                    "request_id": actual_request_id or "unknown"
                },
                start_time=start_time
            )

    async def _create_presentation_in_db(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> str:
        """
        创建或更新演示文稿到数据库
        
        如果请求中包含presentation_id，则更新现有演示文稿
        否则创建新的演示文稿
        """
        try:
            from app.repositories.presentation import PresentationRepository
            from app.schemas.presentation import PresentationCreate, PresentationUpdate
            
            repository = PresentationRepository(self.db)
            
            # 检查是否提供了现有的presentation_id
            if hasattr(request, 'presentation_id') and request.presentation_id:
                presentation_id = request.presentation_id
                
                # 验证演示文稿存在且属于当前用户
                existing_presentation = await repository.get_presentation_by_id(presentation_id)
                if not existing_presentation:
                    raise ValueError(f"演示文稿不存在: {presentation_id}")
                
                if existing_presentation.base.user_id != user_id:
                    raise ValueError(f"无权访问演示文稿: {presentation_id}")
                
                # 更新演示文稿标题（如果需要）
                if request.title and request.title != existing_presentation.base.title:
                    update_data = PresentationUpdate(title=request.title)
                    await repository.update_presentation(presentation_id, update_data)
                
                return presentation_id
            else:
                # 创建新的演示文稿数据
                create_data = PresentationCreate(
                    title=request.title or "未命名演示文稿",
                    thumbnail_url=None,
                    is_public=False,
                    content={},  # 初始为空内容，后续由complete_generation填充
                    theme="default",  # 使用默认主题，因为request没有theme属性
                    image_model=request.image_model
                )
                
                # 保存到数据库
                presentation = await repository.create_presentation(create_data, user_id)
                return presentation.id
            
        except Exception as e:
            # 如果数据库操作失败，生成一个临时ID但记录错误
            from app.utils.logger_helper import LoggerHelper
            LoggerHelper.log_error(
                message="创建/更新演示文稿到数据库失败",
                error=e,
                user_id=user_id,
                operation="presentation_creation_error"
            )
            # 返回一个生成的临时ID作为降级方案
            import uuid
            return f"temp_{uuid.uuid4().hex[:16]}"

