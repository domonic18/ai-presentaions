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
        
        # 准备大纲数据用于XML生成和解析
        outline_items = []
        for i, outline_text in enumerate(request.outline or []):
            outline_items.append({
                "title": f"幻灯片 {i + 1}",
                "points": [outline_text],
                "needs_image": i % 3 == 0  # 每3页需要一张图片
            })
        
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
        
        slides_content = await self._parse_xml_to_slides(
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
            self._content_chunks[chunk_key] = content_chunk
            
            # 更新生成状态
            self._generation_state[request_id]["generated_slides"] += 1
            
            # 流式输出标题事件（包含XML内容）
            title_event = {
                "event": "slide_content",
                "data": {
                    "slide_index": slide_index,
                    "content_type": "title",
                    "content": content_chunk.get("title", f"幻灯片 {slide_index + 1}"),
                    "xml_content": content_chunk.get("content", ""),  # 包含完整的XML内容
                    "progress": (slide_index + 1) / request.slide_count * 50,  # 内容生成占50%
                    "request_id": request_id
                }
            }
            
            # 压缩事件数据
            compressed_event = await self._compress_event_data(title_event)
            yield compressed_event
            
            # 发送内容部分事件（包含XML内容）
            content_event = {
                "event": "slide_content",
                "data": {
                    "slide_index": slide_index,
                    "content_type": "content",
                    "content": content_chunk.get("content", ""),  # 完整的XML内容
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
            if slide_index % 3 == 0:
                yield await self._create_heartbeat_event(request_id)
            
            # # 添加小延迟模拟真实生成过程
            # import asyncio
            # await asyncio.sleep(0.1)
        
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
        # 使用内容生成阶段的request_id，确保状态一致性
        request_id = request.request_id
        if not request_id:
            # 如果没有request_id，尝试查找现有的生成状态
            existing_request_ids = [rid for rid in self._generation_state.keys() 
                                  if self._generation_state[rid].get("user_id") == user_id]
            if existing_request_ids:
                request_id = existing_request_ids[0]
            else:
                request_id = self._generate_request_id()
        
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
                        # 生成图片，使用请求中指定的图片模型
                        image_url = await self._generate_slide_image(
                            content_chunk["image_prompt"], 
                            request.theme or "professional",
                            request.image_model,
                            user_id
                        )
                        
                        if image_url:
                            # 更新分片内容，保存图片元信息
                            content_chunk["image_info"] = image_url
                            self._content_chunks[chunk_key] = content_chunk
                            
                            # 发送图片就绪事件
                            image_event = {
                                "event": "image_ready",
                                "data": {
                                    "slide_index": slide_index,
                                    "image_info": image_url,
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
            outline_items = []
            for i, outline_text in enumerate(request.outline or []):
                outline_items.append({
                    "title": f"幻灯片 {i + 1}",
                    "points": [outline_text],
                    "needs_image": i % 3 == 0  # 每3页需要一张图片
                })
            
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
    
    async def _parse_xml_to_slides(
        self, 
        xml_content: str, 
        outline: List[Dict], 
        expected_slides: int
    ) -> List[Dict[str, Any]]:
        """解析XML内容为幻灯片分片 - 基于现有SlideParser实现"""
        slides = []
        
        try:
            # 使用正则表达式提取各个SECTION（保持与XML结构兼容）
            import re
            section_pattern = r'<SECTION[^>]*>(.*?)</SECTION>'
            sections = re.findall(section_pattern, xml_content, re.DOTALL)
            
            for i, section_content in enumerate(sections):
                if i >= expected_slides:
                    break
                
                # 标题处理：从大纲数据获取（保持与老接口一致性）
                slide_title = outline[i].get("title", f"幻灯片 {i + 1}") if i < len(outline) else f"幻灯片 {i + 1}"
                
                # 图片提示词提取：使用字符串查找方式（兼容老接口实现）
                image_prompt = None
                if '<IMG query="' in section_content:
                    # 使用字符串索引查找方式（与老接口保持一致）
                    start_idx = section_content.find('<IMG query="') + len('<IMG query="')
                    end_idx = section_content.find('"', start_idx)
                    if start_idx > 0 and end_idx > start_idx:
                        image_prompt = section_content[start_idx:end_idx].strip()
                
                # 增强XML格式验证（基于老接口经验）
                if not section_content.strip():
                    logger.warning(f"第 {i + 1} 页内容为空，使用默认内容")
                    section_content = f"<H2>{slide_title}</H2><P>内容生成中...</P>"
                
                slides.append({
                    "title": slide_title,  # 从大纲获取，保持一致性
                    "content": f"<SECTION>{section_content}</SECTION>",
                    "image_prompt": image_prompt,
                    "needs_image": outline[i].get("needs_image", False) if i < len(outline) else False,
                    "slide_index": i
                })
            
            # 如果解析的幻灯片数量不足，补充默认幻灯片
            while len(slides) < expected_slides:
                i = len(slides)
                slide_title = outline[i].get("title", f"幻灯片 {i + 1}") if i < len(outline) else f"幻灯片 {i + 1}"
                
                slides.append({
                    "title": slide_title,
                    "content": f"<SECTION><H2>{slide_title}</H2><P>内容生成中...</P></SECTION>",
                    "image_prompt": None,
                    "needs_image": False,
                    "slide_index": i
                })
                
        except Exception as e:
            logger.error(f"XML解析失败: {e}")
            # 解析失败时创建默认幻灯片（从大纲获取标题）
            slides = []
            for i in range(expected_slides):
                slide_title = outline[i].get("title", f"幻灯片 {i + 1}") if i < len(outline) else f"幻灯片 {i + 1}"
                slides.append({
                    "title": slide_title,
                    "content": f"<SECTION><H2>{slide_title}</H2><P>内容生成中...</P></SECTION>",
                    "image_prompt": None,
                    "needs_image": False,
                    "slide_index": i
                })
        
        return slides
    
    async def _generate_slide_image(self, prompt: str, theme: str, image_model_name: Optional[str] = None, user_id: Optional[str] = None) -> Optional[str]:
        """生成单张幻灯片图片 - 集成现有图片生成服务"""
        try:
            from app.schemas.image_generation import ImageGenerationRequest
            from app.services.image.generation_handler import ImageGenerationHandler
            
            # 使用传入的图片模型名称
            if not image_model_name:
                logger.warning(
                    message="未指定图片生成模型",
                    operation="no_image_model_specified"
                )
                return None
            
            # 创建图片生成请求，开启智能搜索
            image_request = ImageGenerationRequest(
                prompt=prompt,
                model_name=image_model_name,
                search_enabled=True,
                style=f"{theme} presentation style"
            )
            
            # 使用图片生成处理器，传入实际用户ID
            handler = ImageGenerationHandler(self.db)
            response = await handler.handle_generate_image(
                image_request, 
                user_id  # 使用实际用户ID
            )
            
            # 检查响应并返回图片元信息（COS key等）
            if response.success and response.image:
                return {
                    "cos_key": response.image.cos_key,
                    "model_name": response.image.model_name,
                    "width": response.image.width,
                    "height": response.image.height,
                    "storage_type": response.image.storage_type,
                    "is_cos_stored": response.image.is_cos_stored
                }
            else:
                logger.warning(
                    message="图片生成失败",
                    extra_data={
                        "prompt": prompt,
                        "error": response.error or "未知错误"
                    },
                    operation="image_generation_failed"
                )
                return None
            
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
