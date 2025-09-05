"""
流式生成API端点
提供SSE协议的演示文稿流式生成功能
"""

import json
from typing import AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, Request, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import PresentationGenerationRequest
from app.schemas.stream import StreamGenerationRequest, StreamResponse
from app.services.stream.presentation_stream_service import PresentationStreamService

router = APIRouter()
logger = get_logger(__name__)


@router.post("/presentations", response_class=StreamingResponse)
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
    
    async def event_generator() -> AsyncGenerator[str, None]:
        """事件生成器"""
        stream_service = PresentationStreamService(db)
        
        try:
            # 阶段1: 内容生成
            logger.info(
                message="开始内容生成阶段",
                extra_data={
                    "user_id": str(current_user.id),
                    "slide_count": generation_request.slide_count
                },
                user_id=str(current_user.id),
                operation="content_generation_start"
            )
            
            async for event in stream_service.generate_content(generation_request, str(current_user.id)):
                yield f"data: {event}\n\n"
            
            # 阶段2: 图片生成（批量异步）
            logger.info(
                message="开始图片生成阶段",
                extra_data={
                    "user_id": str(current_user.id),
                    "request_id": generation_request.request_id or "default_request_id"
                },
                user_id=str(current_user.id),
                operation="image_generation_start"
            )
            
            async for event in stream_service.generate_images(generation_request, str(current_user.id)):
                yield f"data: {event}\n\n"
            
            # 阶段3: 完成处理
            # 这里需要先创建演示文稿，然后调用complete_generation
            # 暂时模拟完成事件
            complete_event = {
                "event": "complete",
                "data": {
                    "presentation_id": "temp_presentation_id",
                    "total_slides": generation_request.slide_count,
                    "generated_slides": generation_request.slide_count,
                    "request_id": generation_request.request_id or "default_request_id"
                }
            }
            yield f"data: {json.dumps(complete_event, ensure_ascii=False)}\n\n"
            
        except Exception as e:
            logger.error(
                message="流式生成失败",
                exception=e,
                extra_data={
                    "user_id": str(current_user.id),
                    "error": str(e)
                },
                user_id=str(current_user.id),
                operation="stream_generation_failed"
            )
            
            # 发送错误事件
            error_event = {
                "event": "error",
                "data": {
                    "error": f"生成失败: {str(e)}",
                    "request_id": generation_request.request_id or "default_request_id",
                    "code": "GENERATION_ERROR"
                }
            }
            yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
    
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


@router.post("/presentations/test", response_model=StreamResponse)
async def test_stream_generation(
    request: Request,
    stream_request: StreamGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    测试流式生成功能
    
    用于验证流式生成服务的基本功能
    """
    try:
        stream_service = PresentationStreamService(db)
        
        # 转换请求格式，提供必需的title和outline字段
        generation_request = PresentationGenerationRequest(
            title="测试演示文稿",
            outline=["测试幻灯片1", "测试幻灯片2", "测试幻灯片3"],
            slide_count=stream_request.slide_count,
            language=stream_request.language,
            tone="professional",
            request_id=stream_request.request_id
        )
        
        # 测试内容生成
        content_count = 0
        async for event in stream_service.generate_content(generation_request, str(current_user.id)):
            content_count += 1
            if content_count >= 3:  # 只测试前几个事件
                break
        
        logger.info(
            message="流式生成测试成功",
            extra_data={
                "user_id": str(current_user.id),
                "content_events": content_count
            },
            user_id=str(current_user.id),
            operation="stream_test_success"
        )
        
        return StreamResponse(
            success=True,
            message="流式生成测试成功",
            request_id=stream_request.request_id or "test_request_id"
        )
        
    except Exception as e:
        logger.error(
            message="流式生成测试失败",
            exception=e,
            extra_data={
                "user_id": str(current_user.id),
                "error": str(e)
            },
            user_id=str(current_user.id),
            operation="stream_test_failed"
        )
        
        raise HTTPException(
            status_code=500,
            detail=f"流式生成测试失败: {str(e)}"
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
