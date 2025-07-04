"""
AI生成服务
整合所有AI生成功能的统一服务层
"""

import asyncio
import json
import time
from typing import Dict, Any, Optional, List, AsyncGenerator
from uuid import uuid4  # 保留uuid4用于生成session token
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import (
    GenerationRequest, 
    OutlineResponse,
    TitleGenerationRequest,
    TitleGenerationResponse,
    ImageGenerationRequest
)
from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.presentation import PresentationService

logger = get_logger(__name__)


class GenerationSession:
    """生成会话"""
    
    def __init__(self, session_token: str, presentation_id: str, user_id: str, generation_params: Optional[Dict[str, Any]] = None):
        self.session_token = session_token
        self.presentation_id = presentation_id
        self.user_id = user_id
        self.generation_params = generation_params or {}
        self.status = "created"
        self.progress = 0
        self.current_step = "等待开始"
        self.created_at = time.time()
        self.updated_at = time.time()
        self.estimated_time_remaining = 0
        self._lock = asyncio.Lock()
    
    async def update_status(self, status: str, progress: int = None, current_step: str = None):
        """更新会话状态"""
        async with self._lock:
            self.status = status
            if progress is not None:
                self.progress = progress
            if current_step is not None:
                self.current_step = current_step
            self.updated_at = time.time()
            
            # 计算预估剩余时间
            if self.progress > 0:
                elapsed_time = self.updated_at - self.created_at
                estimated_total_time = elapsed_time * 100 / self.progress
                self.estimated_time_remaining = max(0, estimated_total_time - elapsed_time)
            
            logger.info(
                message="会话状态更新",
                extra_data={
                    "session_token": self.session_token,
                    "status": status,
                    "progress": self.progress,
                    "current_step": self.current_step
                },
                user_id=self.user_id,
                operation="session_status_update"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "session_token": self.session_token,
            "presentation_id": self.presentation_id,
            "user_id": self.user_id,
            "generation_params": self.generation_params,
            "status": self.status,
            "progress": self.progress,
            "current_step": self.current_step,
            "estimated_time_remaining": int(self.estimated_time_remaining)
        }


class GenerationSessionManager:
    """生成会话管理器"""
    
    def __init__(self):
        self._sessions: Dict[str, GenerationSession] = {}
        self._cleanup_interval = 3600  # 1小时
        self._max_session_age = 7200  # 2小时
        self._cleanup_task = None
    
    async def create_session(
        self, 
        presentation_id: str, 
        user_id: str,
        generation_params: Optional[Dict[str, Any]] = None
    ) -> GenerationSession:
        """创建新的生成会话"""
        session_token = str(uuid4())
        session = GenerationSession(session_token, presentation_id, user_id, generation_params)
        
        self._sessions[session_token] = session
        
        # 启动清理任务（如果还没有启动）
        if self._cleanup_task is None or self._cleanup_task.done():
            self._cleanup_task = asyncio.create_task(self._cleanup_expired_sessions())
        
        logger.info(
            message="创建生成会话",
            extra_data={
                "session_token": session_token,
                "presentation_id": presentation_id
            },
            user_id=user_id,
            operation="session_create"
        )
        return session
    
    async def get_session(self, session_token: str) -> Optional[GenerationSession]:
        """获取生成会话"""
        return self._sessions.get(session_token)
    
    async def update_session_status(
        self, 
        session_token: str, 
        status: str, 
        progress: int = None, 
        current_step: str = None
    ) -> bool:
        """更新会话状态"""
        session = self._sessions.get(session_token)
        if session:
            await session.update_status(status, progress, current_step)
            return True
        return False
    
    async def remove_session(self, session_token: str) -> bool:
        """移除会话"""
        if session_token in self._sessions:
            session = self._sessions[session_token]
            del self._sessions[session_token]
            logger.info(
                message="移除生成会话",
                extra_data={"session_token": session_token},
                user_id=session.user_id,
                operation="session_remove"
            )
            return True
        return False
    
    async def get_user_sessions(self, user_id: str) -> List[GenerationSession]:
        """获取用户的所有会话"""
        return [
            session for session in self._sessions.values() 
            if session.user_id == user_id
        ]
    
    async def _cleanup_expired_sessions(self):
        """清理过期会话"""
        while True:
            try:
                current_time = time.time()
                expired_sessions = []
                
                for token, session in self._sessions.items():
                    if current_time - session.created_at > self._max_session_age:
                        expired_sessions.append(token)
                
                for token in expired_sessions:
                    await self.remove_session(token)
                
                if expired_sessions:
                    logger.system_event(
                        event="清理过期会话",
                        details={
                            "expired_count": len(expired_sessions),
                            "expired_sessions": expired_sessions
                        }
                    )
                
                await asyncio.sleep(self._cleanup_interval)
                
            except Exception as e:
                logger.error(
                    message="清理过期会话时出错",
                    operation="session_cleanup_error",
                    exception=e
                )
                await asyncio.sleep(60)


class GenerationService:
    """AI生成服务 - 统一的生成服务接口"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.ai_service = PresentationAIService()
        self.session_manager = GenerationSessionManager()
        self.presentation_service = PresentationService(db)
    
    async def create_presentation_and_generate(
        self,
        user_id: str,
        generation_request: GenerationRequest
    ) -> Dict[str, Any]:
        """创建演示文稿并启动生成"""
        try:
            # 创建演示文稿
            from app.schemas.presentation import PresentationCreate
            create_data = PresentationCreate(
                title=generation_request.title,
                content={"description": generation_request.input_content or ""},
                theme=generation_request.theme or "default",
                language=generation_request.language,
                is_public=False
            )
            presentation = await self.presentation_service.create_presentation(
                create_data=create_data,
                user_id=user_id
            )
            
            # 创建生成会话
            session = await self.session_manager.create_session(
                presentation_id=str(presentation.id),
                user_id=str(user_id),
                generation_params=generation_request.model_dump()
            )
            
            logger.user_action(
                action="创建演示文稿并启动AI生成",
                user_id=str(user_id),
                details={
                    "presentation_id": str(presentation.id),
                    "session_token": session.session_token,
                    "slide_count": generation_request.slide_count
                }
            )
            
            return {
                "presentation_id": presentation.id,
                "session_token": "",  # 新架构下为空字符串
                "status": "created"
            }
            
        except Exception as e:
            logger.error(
                message="创建演示文稿和生成会话失败",
                operation="create_presentation_generation_failed",
                exception=e,
                extra_data={
                    "user_id": str(user_id),
                    "title": generation_request.title
                }
            )
            raise
    
    async def stream_generate_content(
        self,
        presentation_id: str,
        user_id: str,
        generation_request: GenerationRequest,
        ai_model_name: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式生成内容"""
        try:
            # 验证演示文稿访问权限
            presentation = await self.presentation_service.get_presentation_by_id(presentation_id, user_id)
            
            # 流式生成内容
            async for event in self.ai_service.generate_content_stream(
                generation_request,
                presentation_id,
                "",  # 不再使用session_token
                ai_model_name,
                self.presentation_service
            ):
                yield event
                
        except Exception as e:
            logger.error(
                message="流式生成内容失败",
                operation="stream_generate_content_failed",
                exception=e,
                extra_data={
                    "presentation_id": presentation_id,
                    "user_id": str(user_id)
                }
            )
            yield {
                "type": "error",
                "error": f"生成失败: {str(e)}"
            }
    
    async def generate_outline(
        self,
        user_id: str,
        generation_request: GenerationRequest
    ) -> OutlineResponse:
        """生成演示文稿大纲"""
        try:
            outline = await self.ai_service.generate_outline_standalone(
                generation_request,
                generation_request.ai_model_name
            )
            
            logger.user_action(
                action="生成演示文稿大纲",
                user_id=str(user_id),
                details={
                    "title": generation_request.title,
                    "slide_count": generation_request.slide_count,
                    "outline_items": len(outline)
                }
            )
            
            return OutlineResponse(
                outline=outline,
                slide_count=len(outline),
                status="success"
            )
            
        except Exception as e:
            logger.error(
                message="生成大纲失败",
                operation="generate_outline_failed",
                exception=e,
                extra_data={
                    "user_id": str(user_id),
                    "title": generation_request.title
                }
            )
            raise
    
    async def generate_title(
        self,
        user_id: str,
        title_request: TitleGenerationRequest
    ) -> TitleGenerationResponse:
        """生成标题"""
        try:
            if title_request.presentation_id:
                # 为现有演示文稿生成标题，验证权限
                presentation = await self.presentation_service.get_presentation_by_id(
                    title_request.presentation_id, 
                    user_id
                )
                
                # 为现有演示文稿生成标题
                result = await self.ai_service.generate_titles(
                    self.presentation_service,
                    title_request.presentation_id,
                    title_request.ai_model_name
                )
                
                return TitleGenerationResponse(
                    title=result["title"],
                    slide_titles=result.get("slide_titles", [])
                )
            elif title_request.content:
                # 根据内容生成标题
                if not title_request.content.strip():
                    raise ValueError("content 不能为空")
                    
                title = await self.ai_service.generate_title_from_content(
                    title_request.content,
                    title_request.ai_model_name
                )
                
                return TitleGenerationResponse(
                    title=title,
                    slide_titles=[]
                )
            else:
                raise ValueError("presentation_id 和 content 至少需要提供一个")
                
        except ValueError:
            # 重新抛出参数错误
            raise
        except Exception as e:
            logger.error(
                message="生成标题失败",
                operation="generate_title_failed",
                exception=e,
                extra_data={
                    "user_id": str(user_id),
                    "presentation_id": title_request.presentation_id
                }
            )
            raise
    
    async def generate_image(
        self,
        user_id: str,
        image_request: ImageGenerationRequest
    ) -> Dict[str, Any]:
        """生成图片"""
        try:
            image_url = await self.ai_service.generate_image_from_text(
                image_request.prompt,
                image_request.ai_model_name,
                quality=image_request.quality,
                size=image_request.size,
                theme_prompt=image_request.theme_prompt
            )
            
            logger.user_action(
                action="生成图片",
                user_id=str(user_id),
                details={
                    "prompt": image_request.prompt[:50],
                    "model": image_request.ai_model_name,
                    "size": image_request.size
                }
            )
            
            return {
                "image_url": image_url,
                "prompt": image_request.prompt,
                "model": image_request.ai_model_name
            }
            
        except Exception as e:
            logger.error(
                message="生成图片失败",
                operation="generate_image_failed",
                exception=e,
                extra_data={
                    "user_id": str(user_id),
                    "prompt": image_request.prompt[:50]
                }
            )
            raise
    
    async def get_session_status(self, session_token: str) -> Optional[Dict[str, Any]]:
        """获取生成会话状态"""
        session = await self.session_manager.get_session(session_token)
        return session.to_dict() if session else None
    
    async def get_user_sessions(self, user_id: str) -> List[Dict[str, Any]]:
        """获取用户的生成会话列表"""
        sessions = await self.session_manager.get_user_sessions(user_id)
        return [session.to_dict() for session in sessions]
    
    async def generate_slides_xml(
        self,
        user_id: str,
        title: str,
        outline: List[str],
        language: str,
        tone: str = "professional"
    ) -> AsyncGenerator[str, None]:
        """生成XML格式的幻灯片内容 - 兼容前端格式"""
        try:
            logger.info(
                message="开始XML幻灯片生成",
                extra_data={
                    "title": title,
                    "outline_count": len(outline),
                    "language": language,
                    "tone": tone
                },
                user_id=user_id,
                operation="slides_xml_generation_start"
            )
            
            # 格式化大纲
            outline_formatted = "\n\n".join(outline)
            slide_count = len(outline)
            
            # 使用AI服务的幻灯片生成器
            from app.services.ai.generators.slide_generator import SlideGenerator
            slide_generator = SlideGenerator()
            
            # 获取模型配置
            model_config = slide_generator.get_text_model_by_name("GPT-4o") or slide_generator.default_text_model
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 渲染prompt模板
            system_prompt = slide_generator.prompt_manager.render_system_prompt(
                "presentation", "slide_xml_generation",
                language=language
            )
            
            user_prompt = slide_generator.prompt_manager.render_user_prompt(
                "presentation", "slide_xml_generation",
                title=title,
                outline_formatted=outline_formatted,
                language=language,
                tone=tone,
                slide_count=slide_count
            )
            
            # 获取模板配置
            template_config = slide_generator.prompt_manager.get_template_config(
                "presentation", "slide_xml_generation"
            )
            temperature = template_config.get('temperature', 0.7)
            max_tokens = template_config.get('max_tokens', 8192)
            
            # 调用AI模型生成内容
            response_text = await slide_generator._call_ai_model(
                model_config=model_config,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 流式返回结果（模拟流式输出）
            if response_text:
                # 将长文本分块流式返回
                chunk_size = 100
                for i in range(0, len(response_text), chunk_size):
                    chunk = response_text[i:i + chunk_size]
                    yield chunk
                    
            logger.info(
                message="XML幻灯片生成完成",
                extra_data={
                    "title": title,
                    "slide_count": slide_count
                },
                user_id=user_id,
                operation="slides_xml_generation_complete"
            )
            
        except Exception as e:
            logger.error(
                message="XML幻灯片生成失败",
                extra_data={
                    "error": str(e),
                    "title": title
                },
                user_id=user_id,
                operation="slides_xml_generation_error",
                exception=e
            )
            raise e
    
    async def generate_outline_markdown(
        self,
        user_id: str,
        prompt: str,
        number_of_cards: int,
        language: str
    ) -> AsyncGenerator[str, None]:
        """生成markdown格式的演示文稿大纲 - 兼容前端格式"""
        try:
            logger.info(
                message="开始Markdown大纲生成",
                extra_data={
                    "prompt": prompt[:100],
                    "number_of_cards": number_of_cards,
                    "language": language
                },
                user_id=user_id,
                operation="outline_markdown_generation_start"
            )
            
            # 使用AI服务的大纲生成器
            from app.services.ai.generators.outline_generator import OutlineGenerator
            outline_generator = OutlineGenerator()
            
            # 获取模型配置
            model_config = outline_generator.get_text_model_by_name("GPT-4o-mini") or outline_generator.default_text_model
            if not model_config:
                raise ValueError("没有可用的文本生成模型配置")
            
            # 渲染prompt模板
            system_prompt = outline_generator.prompt_manager.render_system_prompt(
                "presentation", "outline_markdown_generation",
                language=language
            )
            
            user_prompt = outline_generator.prompt_manager.render_user_prompt(
                "presentation", "outline_markdown_generation",
                prompt=prompt,
                number_of_cards=number_of_cards,
                language=language
            )
            
            # 获取模板配置
            template_config = outline_generator.prompt_manager.get_template_config(
                "presentation", "outline_markdown_generation"
            )
            temperature = template_config.get('temperature', 0.7)
            max_tokens = template_config.get('max_tokens', 4096)
            
            # 调用AI模型生成内容
            response_text = await outline_generator._call_ai_model(
                model_config=model_config,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            # 流式返回结果（模拟流式输出）
            if response_text:
                # 将长文本分块流式返回
                chunk_size = 100
                for i in range(0, len(response_text), chunk_size):
                    chunk = response_text[i:i + chunk_size]
                    yield chunk
                    
            logger.info(
                message="Markdown大纲生成完成",
                extra_data={
                    "prompt": prompt[:50],
                    "number_of_cards": number_of_cards
                },
                user_id=user_id,
                operation="outline_markdown_generation_complete"
            )
            
        except Exception as e:
            logger.error(
                message="Markdown大纲生成失败",
                extra_data={
                    "error": str(e),
                    "prompt": prompt[:50]
                },
                user_id=user_id,
                operation="outline_markdown_generation_error",
                exception=e
            )
            raise e


# 全局会话管理器实例（向后兼容）
session_manager = GenerationSessionManager() 