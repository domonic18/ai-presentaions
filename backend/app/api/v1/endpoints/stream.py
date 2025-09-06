"""
流式生成API端点
提供SSE协议的演示文稿流式生成功能
"""

from typing import AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.presentation import PresentationGenerationRequest
from app.schemas.stream import StreamGenerationRequest, StreamResponse
from app.services.stream.stream_handler import StreamGenerationHandler

router = APIRouter()


@router.post("", response_class=StreamingResponse)
async def stream_presentation_generation(
    request: Request,
    generation_request: PresentationGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    流式生成演示文稿 - SSE实现
    
    支持Server-Sent Events协议，实现渐进式内容生成和图片加载
    """
    
    handler = StreamGenerationHandler(db)
    
    async def event_generator() -> AsyncGenerator[str, None]:
        """事件生成器"""
        async for event in handler.handle_stream_generation(
            generation_request, 
            str(current_user.id),
            request
        ):
            yield event
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            'Cache-Control': 'no-cache',
            'Connection': 'keep-alive',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Credentials': 'true'
        }
    )


@router.get("/presentations/health")
async def stream_health_check():
    """
    SSE连接健康检查
    
    用于检查SSE连接是否正常
    """
    return {
        "status": "healthy",
        "message": "SSE stream endpoint is working"
    }
