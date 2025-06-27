"""
AI生成API接口 - 专门处理幻灯片的AI自动生成
"""

import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Path
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_current_user_from_query, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import (
    GenerationRequest,
    GenerationResponse,
    ImageGenerationRequest,
    TitleGenerationRequest,
    TitleGenerationResponse,
)
from app.services.presentation import PresentationService
from app.services.ai.presentation_ai_service import PresentationAIService
from app.services.generation import session_manager

router = APIRouter()
logger = get_logger(__name__)


@router.post("/create", response_model=GenerationResponse)
async def create_generation_task(
    request: Request,
    generation_request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GenerationResponse:
    """创建AI生成任务"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="AI生成请求",
        extra_data={
            "title": generation_request.title,
            "slide_count": generation_request.slide_count,
            "theme": generation_request.theme
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="ai_generation_request"
    )
    
    try:
        # 首先创建演示文稿
        presentation = await presentation_service.create_presentation(
            user_id=current_user.id,
            title=generation_request.title,
            description="",  # 描述统一为空，主要内容在input_content中
            theme_id=generation_request.theme
        )
        
        # 创建生成会话，并保存生成参数
        session = await session_manager.create_session(
            presentation_id=str(presentation.id),
            user_id=str(current_user.id),
            generation_params=generation_request.dict()  # 保存完整的生成参数
        )
        
        logger.user_action(
            action="创建AI生成任务",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "session_token": session.session_token,
                "slide_count": generation_request.slide_count
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return GenerationResponse(
            presentation_id=str(presentation.id),
            session_token=session.session_token,
            status="created"
        )
        
    except Exception as e:
        logger.error(
            message="AI生成任务创建失败",
            extra_data={
                "error": str(e),
                "title": generation_request.title
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="ai_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"生成任务创建失败: {str(e)}") from e


@router.get("/stream/{session_token}")
async def stream_generation(
    session_token: str = Path(..., description="会话token"),
    presentation_id: Optional[str] = Query(None, description="演示文稿ID"),
    ai_model_name: Optional[str] = Query(None, description="指定使用的AI模型名称"),
    access_token: Optional[str] = Query(None, description="访问令牌"),  # 添加access_token参数用于调试
    current_user: User = Depends(get_current_user_from_query),
    db: AsyncSession = Depends(get_db),
):
    """流式生成接口 (SSE)"""
    
    logger.info(
        message="🚀 SSE流式生成请求开始",
        extra_data={
            "session_token": session_token,
            "presentation_id": presentation_id,
            "ai_model_name": ai_model_name,
            "has_access_token": access_token is not None,
            "user_id": str(current_user.id),
            "user_email": current_user.email
        },
        user_id=str(current_user.id),
        operation="sse_stream_request_start"
    )
    
    # 验证会话
    session = await session_manager.get_session(session_token)
    if not session or session.user_id != str(current_user.id):
        logger.warning(
            message="SSE流式生成认证失败",
            extra_data={
                "session_token": session_token,
                "session_exists": session is not None,
                "session_user_id": session.user_id if session else None
            },
            user_id=str(current_user.id),
            operation="sse_stream_auth_failed"
        )
        raise HTTPException(status_code=404, detail="会话不存在或无权访问")
    
    # 如果没有提供presentation_id，使用会话中的
    if presentation_id is None:
        presentation_id = session.presentation_id
    elif session.presentation_id != presentation_id:
        logger.warning(
            message="演示文稿ID与会话不匹配",
            extra_data={
                "provided_presentation_id": presentation_id,
                "session_presentation_id": session.presentation_id
            },
            user_id=str(current_user.id),
            operation="sse_stream_presentation_mismatch"
        )
        raise HTTPException(status_code=400, detail="演示文稿ID与会话不匹配")
    
    # 检查演示文稿权限
    presentation_service = PresentationService(db)
    presentation = await presentation_service.get_by_id(presentation_id)
    if not presentation or str(presentation.user_id) != str(current_user.id):
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            operation="sse_stream_presentation_access_denied"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    async def generate_stream():
        """流式生成器"""
        try:
            # 初始化AI服务和演示文稿服务
            ai_service = PresentationAIService()
            presentation_service = PresentationService(db)
            
            # 从会话中获取实际的生成参数
            generation_params = session.generation_params
            if not generation_params:
                # 如果会话中没有参数，提供默认值
                logger.warning(
                    message="会话中缺少生成参数，使用默认值",
                    extra_data={"session_token": session_token},
                    user_id=str(current_user.id),
                    operation="generation_params_missing"
                )
                generation_params = {
                    "title": presentation.title,
                    "input_content": "生成一份关于" + presentation.title + "的幻灯片"
                }
            
            # 重构GenerationRequest对象
            generation_request = GenerationRequest(**generation_params)
            
            # 开始流式生成，传递presentation_service以支持数据保存
            async for event in ai_service.generate_content_stream(
                generation_request, 
                presentation_id, 
                session_token,
                ai_model_name,
                presentation_service  # 传递presentation_service
            ):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                # 更新会话状态
                if event.get("type") == "status":
                    await session_manager.update_session_status(
                        session_token, 
                        "generating", 
                        current_step=event.get("status")
                    )
                elif event.get("type") == "complete":
                    await session_manager.update_session_status(
                        session_token, 
                        "completed", 
                        current_step="生成完成"
                    )
                
        except Exception as e:
            logger.error(
                message="流式生成出错",
                operation="stream_generation_error",
                exception=e,
                extra_data={
                    "presentation_id": presentation_id,
                    "session_token": session_token
                },
                user_id=str(current_user.id)
            )
            error_event = {
                "type": "error",
                "error": "生成过程中出现错误，请重试"
            }
            yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
            
            # 更新会话状态为失败
            await session_manager.update_session_status(
                session_token, 
                "failed", 
                current_step="生成失败"
            )
    
    logger.info(
        message="开始流式生成",
        extra_data={
            "presentation_id": presentation_id,
            "session_token": session_token
        },
        user_id=str(current_user.id),
        operation="stream_generation_start"
    )
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
        }
    )


@router.get("/status/{session_token}")
async def get_generation_status(
    session_token: str = Path(..., description="会话token"),
    current_user: User = Depends(get_current_user),
):
    """获取生成状态"""
    
    # 获取会话状态
    session = await session_manager.get_session(session_token)
    if not session or session.user_id != str(current_user.id):
        raise HTTPException(status_code=404, detail="会话不存在或无权访问")
    
    return session.to_dict()


@router.delete("/cancel/{session_token}")
async def cancel_generation(
    session_token: str = Path(..., description="会话token"),
    current_user: User = Depends(get_current_user),
):
    """取消AI生成任务"""
    # 验证会话
    session = await session_manager.get_session(session_token)
    if not session or session.user_id != str(current_user.id):
        raise HTTPException(status_code=404, detail="会话不存在或无权访问")
    
    # 标记会话为已取消
    await session_manager.update_session_status(session_token, "cancelled", current_step="用户取消")
    
    logger.user_action(
        action="取消AI生成任务",
        user_id=str(current_user.id),
        details={"session_token": session_token},
        operation="ai_generation_cancelled"
    )
    
    return {"status": "cancelled", "message": "生成任务已取消"}

@router.post("/outline")
async def generate_outline(
    request: Request,
    generation_request: GenerationRequest,
    current_user: User = Depends(get_current_user),
):
    """生成幻灯片大纲"""
    
    logger.info(
        message="大纲生成请求",
        extra_data={
            "title": generation_request.title,
            "slide_count": generation_request.slide_count,
            "language": generation_request.language,
            "ai_model": generation_request.ai_model_name
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="outline_generation_request"
    )
    
    try:
        # 初始化AI服务
        ai_service = PresentationAIService()
        
        # 使用新的独立大纲生成方法（支持MLflow跟踪）
        outline = await ai_service.generate_outline_standalone(
            generation_request, 
            generation_request.ai_model_name
        )
        
        logger.info(
            message="大纲生成成功",
            extra_data={
                "outline_count": len(outline),
                "slide_count": generation_request.slide_count,
                "ai_model": generation_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_generation_success"
        )
        
        return {
            "outline": outline,
            "slide_count": len(outline),
            "status": "success"
        }
    
    except Exception as e:
        logger.error(
            message="大纲生成失败",
            extra_data={
                "title": generation_request.title,
                "slide_count": generation_request.slide_count,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_generation_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=500,
            detail="大纲生成失败，请重试"
        )


@router.post("/image")
async def generate_image(
    request: Request,
    image_request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
):
    """生成单张图片"""
    
    logger.info(
        message="图片生成请求",
        extra_data={
            "prompt": image_request.prompt[:100] if image_request.prompt else "",
            "ai_model": image_request.ai_model_name,
            "quality": image_request.quality,
            "size": image_request.size
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="image_generation_request"
    )
    
    try:
        # 初始化AI服务
        ai_service = PresentationAIService()
        
        # 生成图片
        image_url = await ai_service.generate_image_from_text(
            image_request.prompt, 
            image_request.ai_model_name,
            quality=image_request.quality,
            size=image_request.size,
            theme_prompt=image_request.theme_prompt
        )
        
        logger.info(
            message="图片生成成功",
            extra_data={
                "prompt": image_request.prompt[:100] if image_request.prompt else "",
                "ai_model": image_request.ai_model_name,
                "has_result": image_url is not None
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_success"
        )
        
        return {
            "image_url": image_url,
            "prompt": image_request.prompt,
            "model": image_request.ai_model_name,
            "status": "success" if image_url else "no_result"
        }
    
    except Exception as e:
        logger.error(
            message="图片生成失败",
            extra_data={
                "prompt": image_request.prompt[:100] if image_request.prompt else "",
                "ai_model": image_request.ai_model_name,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=500,
            detail="图片生成失败，请重试"
        )


@router.post("/title", response_model=TitleGenerationResponse)
async def generate_title(
    request: Request,
    title_request: TitleGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TitleGenerationResponse:
    """生成标题和子标题"""
    
    logger.info(
        message="标题生成请求",
        extra_data={
            "presentation_id": title_request.presentation_id,
            "ai_model": title_request.ai_model_name
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="title_generation_request"
    )
    
    try:
        # 检查演示文稿权限
        presentation_service = PresentationService(db)
        presentation = await presentation_service.get_by_id(title_request.presentation_id)
        if not presentation or str(presentation.user_id) != str(current_user.id):
            raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
        
        # 初始化AI服务
        ai_service = PresentationAIService()
        
        # 生成标题和子标题
        title_result = await ai_service.generate_titles(
            presentation_service,
            title_request.presentation_id,
            title_request.ai_model_name
        )
        
        logger.info(
            message="标题生成成功",
            extra_data={
                "presentation_id": title_request.presentation_id,
                "title": title_result["title"][:50],  # 只记录前50个字符
                "slide_count": len(title_result["slide_titles"]),
                "ai_model": title_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_success"
        )
        
        return TitleGenerationResponse(
            presentation_id=title_request.presentation_id,
            title=title_result["title"],
            slide_titles=title_result["slide_titles"]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="标题生成失败",
            extra_data={
                "presentation_id": title_request.presentation_id,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_error",
            exception=e
        )
        
        raise HTTPException(
            status_code=500,
            detail="标题生成失败，请重试"
        )