"""
幻灯片图片服务 - 负责幻灯片图片的生成和管理
"""

from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.schemas.image_generation import ImageGenerationRequest
from app.services.image.generation_handler import ImageGenerationHandler
from app.core.memory_manager import MemoryManager
from app.services.stream.core.state_manager import StateManager
from app.services.stream.core.event_service import EventService

logger = get_logger(__name__)


class SlideImageService:
    """幻灯片图片服务 - 负责幻灯片图片的生成和管理"""

    def __init__(self, db: AsyncSession, state_manager: StateManager = None):
        self.db = db
        self.memory_manager = MemoryManager()
        self.state_manager = state_manager or StateManager()
        self.event_service = EventService()

    async def generate_images(
        self,
        request: PresentationGenerationRequest,
        user_id: str
    ):
        """批量生成图片"""

        # 获取或创建请求ID
        request_id = self._get_or_create_request_id(request, user_id)

        # 检查生成状态
        if not self._validate_generation_state(request_id, user_id):
            return

        total_slides = self.state_manager.get_state(request_id).total_slides

        # 批量处理所有需要图片的幻灯片
        for slide_index in range(total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            content_chunk = self.memory_manager.get_chunk(chunk_key)

            if content_chunk and self._should_generate_image(content_chunk):
                yield await self._process_slide_image(
                    slide_index, content_chunk, request, user_id, request_id, total_slides
                )

            # 定期发送进度更新
            if slide_index % 3 == 0:
                progress = 50 + (slide_index + 1) / total_slides * 50
                yield await self.event_service.create_progress_event(
                    percent=progress,
                    message="正在生成图片...",
                    request_id=request_id
                )

    def _get_or_create_request_id(self, request: PresentationGenerationRequest, user_id: str) -> str:
        """获取或创建请求ID"""
        if request.request_id:
            return request.request_id

        # 尝试查找现有的生成状态
        user_states = self.state_manager.get_user_states(user_id)
        if user_states:
            return user_states[0].request_id

        # 创建新的请求ID
        return self.state_manager.create_generation_state(
            None, request.slide_count, user_id
        )

    def _validate_generation_state(self, request_id: str, user_id: str) -> bool:
        """验证生成状态"""
        state = self.state_manager.get_state(request_id)
        if not state:
            logger.warning(
                message="未找到生成状态，跳过图片生成",
                extra_data={"request_id": request_id},
                user_id=user_id,
                operation="image_generation_skip"
            )
            return False
        return True

    def _should_generate_image(self, content_chunk: Dict) -> bool:
        """检查是否需要生成图片"""
        return (
            content_chunk.get("needs_image", False) and
            content_chunk.get("image_prompt")
        )

    async def _process_slide_image(
        self,
        slide_index: int,
        content_chunk: Dict,
        request: PresentationGenerationRequest,
        user_id: str,
        request_id: str,
        total_slides: int
    ) -> str:
        """处理单张幻灯片图片生成"""
        try:
            # 生成图片
            image_info = await self._generate_slide_image(
                content_chunk["image_prompt"],
                request.theme or "professional",
                request.image_model,
                user_id
            )

            if image_info:
                # 更新分片内容，保存图片元信息
                content_chunk["image_info"] = image_info
                self.memory_manager.store_chunk(
                    f"{request_id}_slide_{slide_index}", content_chunk
                )

                # 发送图片就绪事件
                progress = 50 + (slide_index + 1) / total_slides * 50
                return await self.event_service.create_image_ready_event(
                    slide_index=slide_index,
                    image_info=image_info,
                    progress=progress,
                    request_id=request_id
                )

        except Exception as e:
            logger.warning(
                message=f"幻灯片 {slide_index} 图片生成失败",
                extra_data={
                    "slide_index": slide_index,
                    "error": str(e)
                },
                user_id=user_id,
                operation="image_generation_failed"
            )

        return ""

    async def _generate_slide_image(
        self,
        prompt: str,
        theme: str,
        image_model_name: Optional[str] = None,
        user_id: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """生成单张幻灯片图片"""

        try:
            # 验证图片模型名称
            if not image_model_name:
                from app.utils.logger_helper import LoggerHelper
                LoggerHelper.log_no_image_model_specified(user_id)
                return None

            # 创建图片生成请求
            image_request = ImageGenerationRequest(
                prompt=prompt,
                model_name=image_model_name,
                search_enabled=True,
                style=f"{theme} presentation style"
            )

            # 使用图片生成处理器
            handler = ImageGenerationHandler(self.db)
            response = await handler.handle_generate_image(
                image_request,
                user_id
            )

            # 检查响应并返回图片元信息
            if response.success and response.image:
                return self._format_image_response(response.image)
            else:
                from app.utils.logger_helper import LoggerHelper
                LoggerHelper.log_image_generation_failure(prompt, response.error, user_id)
                return None

        except Exception as e:
            from app.utils.logger_helper import LoggerHelper
            LoggerHelper.log_image_generation_error(prompt, str(e), user_id)
            return None

    def _format_image_response(self, image) -> Dict[str, Any]:
        """格式化图片响应"""
        return {
            "cos_key": image.cos_key,
            "model_name": image.model_name,
            "width": image.width,
            "height": image.height,
            "storage_type": image.storage_type,
            "is_cos_stored": image.is_cos_stored
        }