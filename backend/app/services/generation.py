"""
生成会话管理服务
负责管理流式生成的会话状态和进度
"""

import asyncio
import json
import time
from typing import Dict, Any, Optional
from uuid import uuid4

from app.core.logging import get_logger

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
    
    async def get_user_sessions(self, user_id: str) -> list[GenerationSession]:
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


# 全局会话管理器实例
session_manager = GenerationSessionManager() 