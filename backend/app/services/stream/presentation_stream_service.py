"""
演示文稿流式生成服务 - 核心协调服务
负责协调各个子服务完成流式生成流程
"""

from typing import Dict, Any, List, Optional, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.services.stream.memory_manager import MemoryManager
from app.services.stream.state_manager import StateManager
from app.services.stream.xml_parser import XMLParserService
from app.services.stream.image_generation_service import ImageGenerationService
from app.services.stream.event_service import EventService

logger = get_logger(__name__)


class PresentationStreamService:
    """演示文稿流式生成服务 - 核心协调服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.memory_manager = MemoryManager()
        self.state_manager = StateManager()
        self.xml_parser = XMLParserService()
        self.image_service = ImageGenerationService(db)
        self.event_service = EventService()
        
    async def generate_content(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[str, None]:
        """流式生成内容，使用分片内存管理"""
        
        # 初始化生成状态
        request_id = self.state_manager.create_generation_state(
            request.request_id, request.slide_count, user_id
        )
        
        logger.info(
            message="开始流式内容生成",
            extra_data={
                "request_id": request_id,
                "total_slides": request.slide_count,
                "user_id": user_id
            },
            user_id=user_id,
            operation="stream_generation_start"
        )
        
        # 准备大纲数据用于XML生成和解析
        outline_items = self._prepare_outline_items(request)
        
        # 阶段1: 批量生成完整XML内容（单次AI交互）
        logger.info(
            message="开始批量生成完整XML内容",
            extra_data={
                "request_id": request_id,
                "total_slides": request.slide_count
            },
            user_id=user_id,
            operation="batch_xml_generation_start"
        )
        
        full_xml_content = await self._generate_full_presentation_xml(request, user_id)
        
        # 阶段2: 解析XML内容为幻灯片分片
        logger.info(
            message="开始解析XML内容为幻灯片分片",
            extra_data={
                "request_id": request_id,
                "xml_length": len(full_xml_content)
            },
            user_id=user_id,
            operation="xml_parsing_start"
        )
        
        slides_content = await self.xml_parser.parse_xml_to_slides(
            full_xml_content, outline_items, request.slide_count
        )
        
        # 阶段3: 模拟流式输出体验
        logger.info(
            message="开始模拟流式输出",
            extra_data={
                "request_id": request_id,
                "parsed_slides": len(slides_content)
            },
            user_id=user_id,
            operation="stream_simulation_start"
        )
        
        for slide_index, content_chunk in enumerate(slides_content):
            # 使用分片存储，避免内存大对象
            chunk_key = f"{request_id}_slide_{slide_index}"
            self.memory_manager.store_chunk(chunk_key, content_chunk)
            
            # 更新生成状态
            self.state_manager.update_generated_slides(request_id)
            
            # 流式输出标题事件
            title_event = await self.event_service.create_slide_content_event(
                slide_index=slide_index,
                content_type="title",
                content=content_chunk.get("title", f"幻灯片 {slide_index + 1}"),
                xml_content=content_chunk.get("content", ""),
                progress=(slide_index + 1) / request.slide_count * 50,
                request_id=request_id
            )
            yield title_event
            
            # 发送内容部分事件
            content_event = await self.event_service.create_slide_content_event(
                slide_index=slide_index,
                content_type="content",
                content=content_chunk.get("content", ""),
                progress=(slide_index + 1) / request.slide_count * 50,
                request_id=request_id
            )
            yield content_event
            
            # 如果有图片提示词，发送图片提示事件
            if content_chunk.get("image_prompt"):
                image_prompt_event = await self.event_service.create_slide_content_event(
                    slide_index=slide_index,
                    content_type="image_prompt",
                    content=content_chunk["image_prompt"],
                    progress=(slide_index + 1) / request.slide_count * 50,
                    request_id=request_id
                )
                yield image_prompt_event
            
            # 定期发送心跳包维持连接
            if slide_index % 3 == 0:
                yield await self.event_service.create_heartbeat_event(request_id)
        
        # 标记内容生成完成
        self.state_manager.mark_content_completed(request_id)
        
        logger.info(
            message="内容生成阶段完成",
            extra_data={
                "request_id": request_id,
                "generated_slides": request.slide_count
            },
            user_id=user_id,
            operation="content_generation_complete"
        )
    
    async def generate_images(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[str, None]:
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
            image_info = await self.image_service.generate_slide_image(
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
    
    async def complete_generation(self, presentation_id: str, request_id: str) -> Dict[str, Any]:
        """单次数据库更新，组装分片内容"""
        
        # 验证生成状态
        state = self.state_manager.get_state(request_id)
        if not state:
            raise ValueError(f"未找到生成状态: {request_id}")
        
        # 从分片存储中组装完整内容
        presentation_data = {
            "slides": [],
            "metadata": {},
            "status": "completed"
        }
        
        # 组装所有幻灯片分片
        for slide_index in range(state.total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            content_chunk = self.memory_manager.get_chunk(chunk_key)
            if content_chunk:
                presentation_data["slides"].append(content_chunk)
                # 及时释放内存
                self.memory_manager.delete_chunk(chunk_key)
        
        # 清理生成状态
        self.state_manager.cleanup_state(request_id)
        
        return {
            "event": "complete",
            "data": {
                "presentation_id": presentation_id,
                "total_slides": state.total_slides,
                "generated_slides": len(presentation_data["slides"]),
                "request_id": request_id
            }
        }
    
    async def _generate_full_presentation_xml(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> str:
        """批量生成完整XML演示文稿 - 单次AI交互"""
        try:
            from app.services.generation.service import GenerationService
            
            # 初始化生成服务
            generation_service = GenerationService(self.db)
            
            # 准备大纲数据
            outline_items = self._prepare_outline_items(request)
            
            # 使用GenerationService的generate_slides_xml方法生成完整XML
            xml_content = ""
            async for chunk in generation_service.generate_slides_xml(
                user_id=user_id,
                title=request.title or "演示文稿",
                outline=[item.get("points", [""])[0] for item in outline_items],
                language=request.language or "zh",
                tone=request.tone or "professional",
                model=request.model
            ):
                xml_content += chunk
            
            return xml_content
            
        except Exception as e:
            logger.error(
                message="批量生成XML失败",
                extra_data={"error": str(e)},
                user_id=user_id,
                operation="batch_xml_generation_error"
            )
            # 批量生成失败时抛出异常，由上层统一处理
            raise ValueError(f"批量生成演示文稿失败: {str(e)}") from e
    
    def _prepare_outline_items(self, request: PresentationGenerationRequest) -> List[Dict]:
        """准备大纲数据"""
        outline_items = []
        for i, outline_text in enumerate(request.outline or []):
            outline_items.append({
                "title": f"幻灯片 {i + 1}",
                "points": [outline_text],
                "needs_image": i % 3 == 0  # 每3页需要一张图片
            })
        return outline_items
    
    def _generate_request_id(self) -> str:
        """生成请求ID"""
        import uuid
        return str(uuid.uuid4())
    
    def cleanup_memory(self, request_id: Optional[str] = None):
        """清理内存中的分片数据"""
        if request_id:
            # 清理特定请求的数据
            self.memory_manager.cleanup_expired()
            self.state_manager.cleanup_state(request_id)
        else:
            # 清理所有数据
            self.memory_manager.clear()
            self.state_manager.cleanup_all_states()
