"""
通用类型定义（从 services/ai/base/types.py 迁移）
"""

from typing import Dict, Any


class ContentChunk:
    """内容块类"""
    
    def __init__(
        self,
        type: str,
        chunk: str,
        slide_index: int = 0,
        element_type: str = "content"
    ):
        self.type = type
        self.chunk = chunk
        self.slide_index = slide_index
        self.element_type = element_type
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type,
            "chunk": self.chunk,
            "slide_index": self.slide_index,
            "element_type": self.element_type
        }


class StatusUpdate:
    """状态更新类"""
    
    def __init__(self, status: str):
        self.status = status
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "status",
            "status": self.status
        }


class SSEEvent:
    """SSE事件基类"""
    
    def __init__(self, event_type: str, data: Dict[str, Any]):
        self.event_type = event_type
        self.data = data
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.event_type,
            **self.data
        }


class SlideContentEvent(SSEEvent):
    """幻灯片内容事件
    
    支持的element_type类型：
    - "title": 幻灯片标题
    - "content": 幻灯片主要内容（支持Markdown格式）
    - "image_prompt": 图片生成提示词
    """
    
    def __init__(self, slide_index: int, element_type: str, content: str):
        super().__init__("chunk", {
            "slide_index": slide_index,
            "element_type": element_type,
            "chunk": content
        })


class StatusEvent(SSEEvent):
    """状态事件"""
    
    def __init__(self, status: str):
        super().__init__("status", {"status": status})


class CompleteEvent(SSEEvent):
    """完成事件"""
    
    def __init__(self, status: str = "生成完成"):
        super().__init__("complete", {"status": status})


class ErrorEvent(SSEEvent):
    """错误事件"""
    
    def __init__(self, error: str):
        super().__init__("error", {"error": error})
