"""
状态管理服务 - 负责生成状态跟踪和请求管理
"""

import threading
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)

# 单例实例
_state_manager_instance = None
_state_manager_lock = threading.Lock()


class GenerationState:
    """生成状态类"""

    def __init__(self, request_id: str, total_slides: int, user_id: str):
        self.request_id = request_id
        self.total_slides = total_slides
        self.generated_slides = 0
        self.status = "generating"
        self.user_id = user_id
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None

    def increment_generated_slides(self):
        """增加已生成幻灯片计数"""
        self.generated_slides += 1

    def mark_content_completed(self):
        """标记内容生成完成"""
        self.status = "content_completed"

    def mark_completed(self):
        """标记全部完成"""
        self.status = "completed"
        self.end_time = datetime.now()

    def mark_failed(self, error: str):
        """标记失败"""
        self.status = f"failed: {error}"
        self.end_time = datetime.now()

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "request_id": self.request_id,
            "total_slides": self.total_slides,
            "generated_slides": self.generated_slides,
            "status": self.status,
            "user_id": self.user_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": (
                (self.end_time - self.start_time).total_seconds()
                if self.end_time
                else None
            ),
        }


class StateManager:
    """状态管理服务 - 负责生成状态跟踪和请求管理"""

    def __init__(self):
        self._generation_states: Dict[str, GenerationState] = {}

    def create_generation_state(
        self, request_id: Optional[str], total_slides: int, user_id: str
    ) -> str:
        """创建生成状态"""
        request_id = request_id or self._generate_request_id()

        state = GenerationState(request_id, total_slides, user_id)
        self._generation_states[request_id] = state

        logger.info(
            message="创建生成状态",
            extra_data={
                "request_id": request_id,
                "total_slides": total_slides,
                "user_id": user_id,
            },
            operation="create_generation_state",
        )

        return request_id

    def get_state(self, request_id: str) -> Optional[GenerationState]:
        """获取生成状态"""
        return self._generation_states.get(request_id)

    def update_generated_slides(self, request_id: str):
        """更新已生成幻灯片计数"""
        if state := self.get_state(request_id):
            state.increment_generated_slides()

    def mark_content_completed(self, request_id: str):
        """标记内容生成完成"""
        if state := self.get_state(request_id):
            state.mark_content_completed()

    def mark_completed(self, request_id: str):
        """标记全部完成"""
        if state := self.get_state(request_id):
            state.mark_completed()

    def mark_failed(self, request_id: str, error: str):
        """标记失败"""
        if state := self.get_state(request_id):
            state.mark_failed(error)

    def get_user_states(self, user_id: str) -> List[GenerationState]:
        """获取用户的所有生成状态"""
        return [
            state
            for state in self._generation_states.values()
            if state.user_id == user_id
        ]

    def cleanup_state(self, request_id: str):
        """清理特定请求的状态"""
        if request_id in self._generation_states:
            del self._generation_states[request_id]
            logger.debug(
                message="清理生成状态",
                extra_data={"request_id": request_id},
                operation="cleanup_state",
            )

    def cleanup_all_states(self):
        """清理所有状态"""
        self._generation_states.clear()
        logger.info(message="清理所有生成状态", operation="cleanup_all_states")

    def get_all_states(self) -> Dict[str, GenerationState]:
        """获取所有状态"""
        return self._generation_states.copy()

    def _generate_request_id(self) -> str:
        """生成请求ID"""
        return str(uuid.uuid4())

    @classmethod
    def get_instance(cls) -> 'StateManager':
        """获取单例实例"""
        global _state_manager_instance
        
        if _state_manager_instance is None:
            with _state_manager_lock:
                if _state_manager_instance is None:
                    _state_manager_instance = cls()
        
        return _state_manager_instance
