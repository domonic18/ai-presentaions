"""
幻灯片内容服务 - 负责幻灯片内容的生成和管理
"""

from typing import Dict, Any, List, AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.core.memory_manager import MemoryManager
from app.services.stream.core.state_manager import StateManager
from app.utils.xml_parser import XMLParserService
from app.services.stream.core.event_service import EventService

logger = get_logger(__name__)


class SlideContentService:
    """幻灯片内容服务 - 负责幻灯片内容的生成和管理"""
    
    def __init__(self, db: AsyncSession, state_manager: StateManager = None, memory_manager: MemoryManager = None):
        self.db = db
        self.memory_manager = memory_manager or MemoryManager.get_instance()
        self.state_manager = state_manager or StateManager.get_instance()
        self.xml_parser = XMLParserService()
        self.event_service = EventService()
    
    async def generate_full_presentation_xml(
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
        
        full_xml_content = await self.generate_full_presentation_xml(request, user_id)
        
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
    
    def _prepare_outline_items(self, request: PresentationGenerationRequest) -> List[Dict]:
        """准备大纲数据"""
        outline_items = []
        for i, outline_text in enumerate(request.outline or []):
            outline_items.append({
                "title": f"幻灯片 {i + 1}",
                "points": [outline_text],
                "needs_image": True  # 所有幻灯片都需要图片，由XML内容决定具体是否需要
            })
        return outline_items