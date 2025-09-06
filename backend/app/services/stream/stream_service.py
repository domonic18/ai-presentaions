"""
演示文稿流式生成服务 - 核心协调服务
负责协调各个子服务完成流式生成流程
"""

from typing import Dict, Any, Optional, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.core.memory_manager import MemoryManager
from app.services.stream.core.state_manager import StateManager
from app.services.stream.core.event_service import EventService
from app.services.stream.slide_content_service import SlideContentService
from app.services.stream.slide_image_service import SlideImageService

logger = get_logger(__name__)


class PresentationStreamService:
    """演示文稿流式生成服务 - 核心协调服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.memory_manager = MemoryManager.get_instance()
        self.state_manager = StateManager.get_instance()
        self.event_service = EventService()
        self.slide_content_service = SlideContentService(db, self.state_manager, self.memory_manager)
        self.slide_image_service = SlideImageService(db, self.state_manager, self.memory_manager)
        
    async def generate_content(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[str, None]:
        """流式生成内容，使用分片内存管理"""
        async for event in self.slide_content_service.generate_content(request, user_id):
            yield event
    
    async def generate_images(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[str, None]:
        """批量生成图片"""
        async for event in self.slide_image_service.generate_images(request, user_id):
            yield event
    
    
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
        
        # 保存演示文稿内容到数据库
        await self._save_presentation_content(presentation_id, presentation_data)
        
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
    
    async def _save_presentation_content(self, presentation_id: str, presentation_data: Dict[str, Any]) -> None:
        """保存演示文稿内容到数据库"""
        try:
            from app.repositories.presentation import PresentationRepository
            
            repository = PresentationRepository(self.db)
            
            # 更新演示文稿内容
            from app.schemas.presentation import PresentationUpdate
            update_data = PresentationUpdate(content=presentation_data)
            await repository.update_presentation(presentation_id, update_data)
            
            logger.info(
                message="演示文稿内容保存成功",
                extra_data={
                    "presentation_id": presentation_id,
                    "slide_count": len(presentation_data.get("slides", []))
                },
                operation="presentation_content_saved"
            )
            
        except Exception as e:
            logger.error(
                message="保存演示文稿内容失败",
                extra_data={
                    "presentation_id": presentation_id,
                    "error": str(e)
                },
                operation="presentation_content_save_error"
            )
            # 不重新抛出异常，避免影响流式响应
    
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
