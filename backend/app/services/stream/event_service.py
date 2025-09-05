"""
事件生成服务 - 负责SSE事件的创建和格式化
"""

import json
from datetime import datetime
from typing import Dict, Any, Optional

from app.core.logging import get_logger
from app.services.stream.compression import compress_data

logger = get_logger(__name__)


class EventService:
    """事件生成服务 - 负责SSE事件的创建和格式化"""
    
    def __init__(self):
        pass
    
    async def create_slide_content_event(
        self,
        slide_index: int,
        content_type: str,
        content: str,
        xml_content: Optional[str] = None,
        progress: float = 0.0,
        request_id: str = ""
    ) -> str:
        """创建幻灯片内容事件"""
        
        event_data = {
            "event": "slide_content",
            "data": {
                "slide_index": slide_index,
                "content_type": content_type,
                "content": content,
                "progress": progress,
                "request_id": request_id
            }
        }
        
        # 如果是标题事件，包含XML内容
        if content_type == "title" and xml_content:
            event_data["data"]["xml_content"] = xml_content
        
        return await self._compress_event_data(event_data)
    
    async def create_image_ready_event(
        self,
        slide_index: int,
        image_info: Dict[str, Any],
        progress: float = 0.0,
        request_id: str = ""
    ) -> str:
        """创建图片就绪事件"""
        
        event_data = {
            "event": "image_ready",
            "data": {
                "slide_index": slide_index,
                "image_info": image_info,
                "progress": progress,
                "request_id": request_id
            }
        }
        
        return await self._compress_event_data(event_data)
    
    async def create_progress_event(
        self,
        percent: float,
        message: str,
        request_id: str = ""
    ) -> str:
        """创建进度事件"""
        
        event_data = {
            "event": "progress",
            "data": {
                "percent": percent,
                "message": message,
                "request_id": request_id
            }
        }
        
        return await self._compress_event_data(event_data)
    
    async def create_heartbeat_event(self, request_id: str = "") -> str:
        """创建心跳事件"""
        
        event_data = {
            "event": "heartbeat",
            "data": {
                "request_id": request_id,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        return json.dumps(event_data, ensure_ascii=False)
    
    async def create_complete_event(
        self,
        presentation_id: str,
        total_slides: int,
        generated_slides: int,
        request_id: str = ""
    ) -> str:
        """创建完成事件"""
        
        event_data = {
            "event": "complete",
            "data": {
                "presentation_id": presentation_id,
                "total_slides": total_slides,
                "generated_slides": generated_slides,
                "request_id": request_id
            }
        }
        
        return await self._compress_event_data(event_data)
    
    async def create_error_event(
        self,
        error_message: str,
        error_code: str = "GENERATION_ERROR",
        request_id: str = ""
    ) -> str:
        """创建错误事件"""
        
        event_data = {
            "event": "error",
            "data": {
                "error": error_message,
                "code": error_code,
                "request_id": request_id
            }
        }
        
        return await self._compress_event_data(event_data)
    
    async def _compress_event_data(self, event_data: Dict[str, Any]) -> str:
        """压缩事件数据"""
        try:
            return compress_data(event_data)
        except Exception as e:
            logger.warning(
                message="事件数据压缩失败，使用原始JSON",
                extra_data={"error": str(e)},
                operation="event_compression_failed"
            )
            return json.dumps(event_data, ensure_ascii=False)