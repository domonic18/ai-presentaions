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

    def __init__(self, db: AsyncSession, state_manager: StateManager = None, memory_manager: MemoryManager = None):
        self.db = db
        self.memory_manager = memory_manager or MemoryManager.get_instance()
        self.state_manager = state_manager or StateManager.get_instance()
        self.event_service = EventService()

    async def generate_images(
        self,
        request: PresentationGenerationRequest,
        user_id: str
    ):
        """批量生成图片"""

        # 获取或创建请求ID
        request_id = self._get_or_create_request_id(request, user_id)
        
        # 添加调试信息 - 检查请求ID和状态
        logger.debug(
            message="开始图片生成流程",
            extra_data={
                "request_id": request_id,
                "user_id": user_id,
                "image_model": request.image_model,
                "total_slides_expected": request.slide_count
            },
            user_id=user_id,
            operation="image_generation_start"
        )

        # 检查生成状态
        if not self._validate_generation_state(request_id, user_id):
            logger.warning(
                message="图片生成跳过: 生成状态验证失败",
                extra_data={
                    "request_id": request_id,
                    "state_exists": bool(self.state_manager.get_state(request_id))
                },
                user_id=user_id,
                operation="image_generation_skip"
            )
            return

        state = self.state_manager.get_state(request_id)
        total_slides = state.total_slides if state and hasattr(state, 'total_slides') else request.slide_count

        # 批量处理所有需要图片的幻灯片
        for slide_index in range(total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            
            # 添加调试信息 - 检查内存分片键
            logger.debug(
                message=f"尝试获取内存分片",
                extra_data={
                    "slide_index": slide_index,
                    "chunk_key": chunk_key,
                    "total_slides": total_slides
                },
                user_id=user_id,
                operation="memory_chunk_retrieve"
            )
            
            content_chunk = self.memory_manager.get_chunk(chunk_key)
            
            # 添加调试信息 - 检查内容分片
            logger.debug(
                message=f"检查幻灯片 {slide_index} 图片生成",
                extra_data={
                    "slide_index": slide_index,
                    "chunk_key": chunk_key,
                    "content_chunk_exists": bool(content_chunk),
                    "needs_image": content_chunk.get("needs_image", False) if content_chunk else False,
                    "has_image_prompt": bool(content_chunk.get("image_prompt")) if content_chunk else False,
                    "content_chunk_keys": list(content_chunk.keys()) if content_chunk else []
                },
                user_id=user_id,
                operation="slide_image_check"
            )
            
            # 调试：检查内存管理器状态
            logger.debug(
                message=f"内存管理器状态检查",
                extra_data={
                    "slide_index": slide_index,
                    "memory_manager_id": id(self.memory_manager),
                    "chunk_exists_in_memory": self.memory_manager.has_chunk(chunk_key),
                    "all_chunk_keys": list(self.memory_manager._memory_store.keys()) if hasattr(self.memory_manager, '_memory_store') else "no _memory_store attr"
                },
                user_id=user_id,
                operation="memory_manager_check"
            )

            if content_chunk and self._should_generate_image(content_chunk):
                logger.debug(
                    message=f"开始生成幻灯片 {slide_index} 图片",
                    extra_data={
                        "slide_index": slide_index,
                        "image_prompt": content_chunk.get("image_prompt")
                    },
                    user_id=user_id,
                    operation="slide_image_generation_start"
                )
                yield await self._process_slide_image(
                    slide_index, content_chunk, request, user_id, request_id, total_slides
                )
            else:
                # 添加调试信息 - 为什么没有生成图片
                logger.debug(
                    message=f"跳过幻灯片 {slide_index} 图片生成",
                    extra_data={
                        "slide_index": slide_index,
                        "has_content_chunk": bool(content_chunk),
                        "should_generate_image": self._should_generate_image(content_chunk) if content_chunk else False,
                        "needs_image": content_chunk.get("needs_image", False) if content_chunk else False,
                        "has_image_prompt": bool(content_chunk.get("image_prompt")) if content_chunk else False
                    },
                    user_id=user_id,
                    operation="slide_image_generation_skip"
                )

            # 只有在实际生成图片时才发送进度更新
            if content_chunk and self._should_generate_image(content_chunk):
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

        # 创建新的请求ID - 使用与内容生成相同的状态管理器实例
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
        
        # 确保状态有total_slides属性
        if not hasattr(state, 'total_slides') or state.total_slides <= 0:
            logger.warning(
                message="生成状态无效，缺少total_slides",
                extra_data={
                    "request_id": request_id,
                    "has_total_slides": hasattr(state, 'total_slides'),
                    "total_slides_value": getattr(state, 'total_slides', None)
                },
                user_id=user_id,
                operation="image_generation_skip"
            )
            return False
            
        return True

    def _should_generate_image(self, content_chunk: Dict) -> bool:
        """检查是否需要生成图片"""
        needs_image = content_chunk.get("needs_image", False)
        image_prompt = content_chunk.get("image_prompt")
        
        # 如果需要图片但没有图片提示词，尝试生成默认提示词
        if needs_image and not image_prompt:
            title = content_chunk.get("title", "")
            content = content_chunk.get("content", "")
            if title or content:
                # 生成基于标题和内容的默认图片提示词
                content_chunk["image_prompt"] = f"{title}: {content[:100]}" if content else title
                return True
        
        return needs_image and bool(image_prompt)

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
            # 添加调试信息 - 检查图像模型
            logger.debug(
                message=f"开始生成幻灯片 {slide_index} 图片",
                extra_data={
                    "slide_index": slide_index,
                    "image_prompt": content_chunk.get("image_prompt"),
                    "image_model": request.image_model,
                    "theme": request.theme
                },
                user_id=user_id,
                operation="image_generation_start"
            )
            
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
            else:
                # 图片生成失败，返回错误事件
                progress = 50 + (slide_index + 1) / total_slides * 50
                return await self.event_service.create_error_event(
                    error_message=f"幻灯片 {slide_index + 1} 图片生成失败: 未指定图片模型或生成失败",
                    error_code="IMAGE_GENERATION_FAILED",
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
            
            # 即使图片生成失败，也返回一个错误事件
            progress = 50 + (slide_index + 1) / total_slides * 50
            return await self.event_service.create_error_event(
                error_message=f"幻灯片 {slide_index + 1} 图片生成失败: {str(e)}",
                error_code="IMAGE_GENERATION_ERROR",
                request_id=request_id
            )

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
                logger.warning(
                    message="图片生成失败: 未指定图片模型",
                    extra_data={
                        "prompt": prompt,
                        "image_model_name": image_model_name,
                        "theme": theme
                    },
                    user_id=user_id,
                    operation="image_generation_no_model"
                )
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
                logger.debug(
                    message="图片生成成功",
                    extra_data={
                        "prompt": prompt,
                        "model_name": image_model_name,
                        "image_id": response.image.id if response.image else None
                    },
                    user_id=user_id,
                    operation="image_generation_success"
                )
                return self._format_image_response(response.image)
            else:
                from app.utils.logger_helper import LoggerHelper
                LoggerHelper.log_image_generation_failure(prompt, response.error, user_id)
                logger.warning(
                    message="图片生成失败: 生成器返回失败",
                    extra_data={
                        "prompt": prompt,
                        "model_name": image_model_name,
                        "error": response.error
                    },
                    user_id=user_id,
                    operation="image_generation_failed"
                )
                return None

        except Exception as e:
            from app.utils.logger_helper import LoggerHelper
            LoggerHelper.log_image_generation_error(prompt, str(e), user_id)
            return None

    def _format_image_response(self, image) -> Dict[str, Any]:
        """格式化图片响应"""
        return {
            "id": image.id,
            "url": image.url if hasattr(image, 'url') else "",
            "cos_key": image.cos_key,
            "model_name": image.model_name,
            "width": image.width,
            "height": image.height,
            "storage_type": image.storage_type,
            "is_cos_stored": image.is_cos_stored
        }