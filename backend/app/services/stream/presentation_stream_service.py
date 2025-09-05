"""
演示文稿流式生成服务
实现SSE流式输出，支持分片内存管理和批量更新
"""

import json
import base64
import gzip
from typing import Dict, Any, List, Optional, AsyncGenerator
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.services.ai.presentation_ai_service import PresentationAIService

logger = get_logger(__name__)


class PresentationStreamService:
    """演示文稿流式生成服务 - 支持SSE协议和内存优化"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ai_service = PresentationAIService()
        self._content_chunks: Dict[str, Any] = {}  # 分片存储内容
        self._generation_state: Dict[str, Dict] = {}  # 生成状态跟踪
        
    async def generate_content(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式生成内容，使用分片内存管理"""
        
        # 初始化生成状态
        request_id = request.request_id or self._generate_request_id()
        self._generation_state[request_id] = {
            "total_slides": request.slide_count,
            "generated_slides": 0,
            "status": "generating",
            "user_id": user_id,
            "start_time": datetime.now()
        }
        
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
        
        # 分片生成幻灯片内容
        for slide_index in range(request.slide_count):
            # 生成单张幻灯片内容
            content_chunk = await self._generate_slide_content(slide_index, request, user_id)
            
            # 使用分片存储，避免内存大对象
            chunk_key = f"{request_id}_slide_{slide_index}"
            self._content_chunks[chunk_key] = content_chunk
            
            # 更新生成状态
            self._generation_state[request_id]["generated_slides"] += 1
            
            # 流式输出内容事件
            event_data = {
                "event": "slide_content",
                "data": {
                    "slide_index": slide_index,
                    "content_type": "title",
                    "content": content_chunk.get("title", f"幻灯片 {slide_index + 1}"),
                    "progress": (slide_index + 1) / request.slide_count * 50,  # 内容生成占50%
                    "request_id": request_id
                }
            }
            
            # 压缩事件数据
            compressed_event = await self._compress_event_data(event_data)
            yield compressed_event
            
            # 发送内容部分
            content_event = {
                "event": "slide_content",
                "data": {
                    "slide_index": slide_index,
                    "content_type": "content",
                    "content": content_chunk.get("content", ""),
                    "progress": (slide_index + 1) / request.slide_count * 50,
                    "request_id": request_id
                }
            }
            yield await self._compress_event_data(content_event)
            
            # 如果有图片提示词，发送图片提示事件
            if content_chunk.get("image_prompt"):
                image_event = {
                    "event": "slide_content",
                    "data": {
                        "slide_index": slide_index,
                        "content_type": "image_prompt",
                        "content": content_chunk["image_prompt"],
                        "progress": (slide_index + 1) / request.slide_count * 50,
                        "request_id": request_id
                    }
                }
                yield await self._compress_event_data(image_event)
            
            # 定期发送心跳包维持连接
            if slide_index % 5 == 0:
                yield await self._create_heartbeat_event(request_id)
        
        # 标记内容生成完成
        self._generation_state[request_id]["status"] = "content_completed"
        
        logger.info(
            message="内容生成阶段完成",
            extra_data={
                "request_id": request_id,
                "generated_slides": self._generation_state[request_id]["generated_slides"]
            },
            user_id=user_id,
            operation="content_generation_complete"
        )
    
    async def generate_images(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """批量生成图片"""
        request_id = request.request_id or self._generate_request_id()
        
        if request_id not in self._generation_state:
            logger.warning(
                message="未找到生成状态，跳过图片生成",
                extra_data={"request_id": request_id},
                user_id=user_id,
                operation="image_generation_skip"
            )
            return
        
        total_slides = self._generation_state[request_id]["total_slides"]
        
        # 批量处理所有需要图片的幻灯片
        for slide_index in range(total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            if chunk_key in self._content_chunks:
                content_chunk = self._content_chunks[chunk_key]
                
                if content_chunk.get("needs_image", False) and content_chunk.get("image_prompt"):
                    try:
                        # 生成图片
                        image_url = await self._generate_slide_image(
                            content_chunk["image_prompt"], 
                            request.theme or "professional"
                        )
                        
                        if image_url:
                            # 更新分片内容
                            content_chunk["image_url"] = image_url
                            self._content_chunks[chunk_key] = content_chunk
                            
                            # 发送图片就绪事件
                            image_event = {
                                "event": "image_ready",
                                "data": {
                                    "slide_index": slide_index,
                                    "image_url": image_url,
                                    "progress": 50 + (slide_index + 1) / total_slides * 50,  # 图片生成占50%
                                    "request_id": request_id
                                }
                            }
                            yield await self._compress_event_data(image_event)
                            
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
            
            # 定期发送进度更新
            if slide_index % 3 == 0:
                progress_event = {
                    "event": "progress",
                    "data": {
                        "percent": 50 + (slide_index + 1) / total_slides * 50,
                        "message": "正在生成图片...",
                        "request_id": request_id
                    }
                }
                yield await self._compress_event_data(progress_event)
    
    async def complete_generation(self, presentation_id: str, request_id: str) -> Dict[str, Any]:
        """单次数据库更新，组装分片内容"""
        if request_id not in self._generation_state:
            raise ValueError(f"未找到生成状态: {request_id}")
        
        # 从分片存储中组装完整内容
        presentation_data = {
            "slides": [],
            "metadata": {},
            "status": "completed"
        }
        
        # 组装所有幻灯片分片
        total_slides = self._generation_state[request_id]["total_slides"]
        for slide_index in range(total_slides):
            chunk_key = f"{request_id}_slide_{slide_index}"
            if chunk_key in self._content_chunks:
                presentation_data["slides"].append(self._content_chunks[chunk_key])
                # 及时释放内存
                del self._content_chunks[chunk_key]
        
        # 清理生成状态
        if request_id in self._generation_state:
            del self._generation_state[request_id]
        
        return {
            "event": "complete",
            "data": {
                "presentation_id": presentation_id,
                "total_slides": total_slides,
                "generated_slides": len(presentation_data["slides"]),
                "request_id": request_id
            }
        }
    
    async def _generate_slide_content(
        self, 
        slide_index: int, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> Dict[str, Any]:
        """生成单张幻灯片内容"""
        try:
            # 这里调用现有的AI服务生成内容
            # 实际实现需要根据现有代码调整
            return {
                "title": f"幻灯片 {slide_index + 1}",
                "content": f"这是第 {slide_index + 1} 页的内容",
                "image_prompt": f"幻灯片 {slide_index + 1} 相关图片",
                "needs_image": slide_index % 3 == 0,  # 每3页需要一张图片
                "slide_index": slide_index
            }
        except Exception as e:
            logger.error(
                message=f"生成幻灯片 {slide_index} 内容失败",
                extra_data={
                    "slide_index": slide_index,
                    "error": str(e)
                },
                user_id=user_id,
                operation="slide_content_generation_error"
            )
            # 返回默认内容
            return {
                "title": f"幻灯片 {slide_index + 1}",
                "content": f"第 {slide_index + 1} 页内容生成中遇到问题",
                "needs_image": False,
                "slide_index": slide_index
            }
    
    async def _generate_slide_image(self, prompt: str, theme: str) -> Optional[str]:
        """生成单张幻灯片图片"""
        try:
            # 这里调用现有的图片生成服务
            # 实际实现需要根据现有代码调整
            return f"https://example.com/images/{hash(prompt)}.jpg"
        except Exception as e:
            logger.warning(
                message="图片生成失败",
                extra_data={
                    "prompt": prompt,
                    "error": str(e)
                },
                operation="image_generation_error"
            )
            return None
    
    async def _compress_event_data(self, event_data: Dict) -> str:
        """压缩事件数据"""
        try:
            # 使用gzip压缩大数据事件
            event_json = json.dumps(event_data, ensure_ascii=False)
            if len(event_json) > 1024:  # 大于1KB的数据进行压缩
                compressed = gzip.compress(event_json.encode('utf-8'))
                return base64.b64encode(compressed).decode('utf-8')
            else:
                return event_json
        except Exception:
            # 压缩失败时回退到原始JSON
            return json.dumps(event_data, ensure_ascii=False)
    
    async def _create_heartbeat_event(self, request_id: str) -> str:
        """创建心跳事件"""
        return json.dumps({
            "event": "heartbeat",
            "data": {
                "request_id": request_id,
                "timestamp": datetime.now().isoformat()
            }
        }, ensure_ascii=False)
    
    def _generate_request_id(self) -> str:
        """生成请求ID"""
        import uuid
        return str(uuid.uuid4())
    
    def cleanup_memory(self, request_id: Optional[str] = None):
        """清理内存中的分片数据"""
        if request_id:
            # 清理特定请求的数据
            keys_to_remove = [key for key in self._content_chunks.keys() if key.startswith(f"{request_id}_")]
            for key in keys_to_remove:
                del self._content_chunks[key]
            
            if request_id in self._generation_state:
                del self._generation_state[request_id]
        else:
            # 清理所有数据
            self._content_chunks.clear()
            self._generation_state.clear()
