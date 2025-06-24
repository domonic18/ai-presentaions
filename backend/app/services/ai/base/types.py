"""
AI服务数据类型定义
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