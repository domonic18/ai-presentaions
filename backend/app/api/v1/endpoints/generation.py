"""
AI生成API接口 - 参考Presenton架构的分离式设计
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
    OutlineResponse,
)
from app.services.presentation import PresentationService
from app.services.ai.presentation_ai_service import PresentationAIService

router = APIRouter()
logger = get_logger(__name__)


@router.post("/data", response_model=GenerationResponse)
async def create_generation_data(
    request: Request,
    generation_request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> GenerationResponse:
    """创建演示文稿并启动后台生成任务 - 参考Presenton的POST /ppt/generate/data"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="AI生成数据请求",
        extra_data={
            "title": generation_request.title,
            "slide_count": generation_request.slide_count,
            "theme": generation_request.theme
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="ai_generation_data_request"
    )
    
    try:
        # 创建演示文稿
        presentation = await presentation_service.create_presentation(
            user_id=current_user.id,
            title=generation_request.title,
            description="",
            theme_id=generation_request.theme
        )
        
        # 启动后台生成任务（异步，不阻塞响应）
        # 这里只是标记生成已开始，实际生成在stream接口中进行
        
        logger.user_action(
            action="创建AI生成数据任务",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "slide_count": generation_request.slide_count
            },
            request_id=getattr(request.state, "request_id", None)
        )
        
        return GenerationResponse(
            presentation_id=str(presentation.id),
            session_token="",  # 不再使用session_token
            status="created"
        )
        
    except Exception as e:
        logger.error(
            message="AI生成数据任务创建失败",
            extra_data={
                "error": str(e),
                "title": generation_request.title
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="ai_generation_data_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"生成任务创建失败: {str(e)}") from e


@router.get("/stream")
async def stream_generation(
    presentation_id: str = Query(..., description="演示文稿ID"),
    ai_model_name: Optional[str] = Query(None, description="指定使用的AI模型名称"),
    access_token: Optional[str] = Query(None, description="访问令牌"),
    current_user: User = Depends(get_current_user_from_query),
    db: AsyncSession = Depends(get_db),
):
    """流式生成接口 - 参考Presenton的GET /ppt/generate/stream"""
    
    logger.info(
        message="🚀 SSE流式生成请求开始",
        extra_data={
            "presentation_id": presentation_id,
            "ai_model_name": ai_model_name,
            "user_id": str(current_user.id),
            "user_email": current_user.email
        },
        user_id=str(current_user.id),
        operation="sse_stream_request_start"
    )
    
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
            # 初始化AI服务
            ai_service = PresentationAIService()
            
            # 构建生成请求（从演示文稿信息中获取）
            generation_request = GenerationRequest(
                title=presentation.title,
                input_content=f"生成一份关于{presentation.title}的专业幻灯片演示",
                slide_count=8,  # 默认8页
                theme=presentation.theme_id or "professional",
                language="zh-CN",
                ai_model_name=ai_model_name or "GPT-4o"
            )
            
            # 开始流式生成，直接在生成过程中保存到数据库
            async for event in ai_service.generate_content_stream(
                generation_request, 
                presentation_id, 
                "",  # 不再使用session_token
                ai_model_name,
                presentation_service
            ):
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
        except Exception as e:
            logger.error(
                message="流式生成出错",
                operation="stream_generation_error",
                exception=e,
                extra_data={"presentation_id": presentation_id},
                user_id=str(current_user.id)
            )
            error_event = {
                "type": "error",
                "error": "生成过程中出现错误，请重试"
            }
            yield f"data: {json.dumps(error_event, ensure_ascii=False)}\n\n"
    
    logger.info(
        message="开始流式生成",
        extra_data={"presentation_id": presentation_id},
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


@router.post("/outline", response_model=OutlineResponse)
async def generate_outline(
    request: Request,
    generation_request: GenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OutlineResponse:
    """生成演示文稿大纲"""
    
    logger.info(
        message="大纲生成请求",
        extra_data={
            "title": generation_request.title,
            "slide_count": generation_request.slide_count,
            "ai_model": generation_request.ai_model_name
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="outline_generation_request"
    )
    
    try:
        # 初始化AI服务
        ai_service = PresentationAIService()
        
        # 生成大纲
        outline_data = await ai_service.outline_generator.generate(
            generation_request,
            generation_request.ai_model_name
        )
        
        logger.info(
            message="大纲生成成功",
            extra_data={
                "title": generation_request.title,
                "outline_count": len(outline_data),
                "slide_count": generation_request.slide_count,
                "ai_model": generation_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_generation_success"
        )
        
        return OutlineResponse(
            outline=outline_data,
            slide_count=len(outline_data),
            status="success"
        )
        
    except Exception as e:
        logger.error(
            message="大纲生成失败",
            extra_data={
                "error": str(e),
                "title": generation_request.title
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"大纲生成失败: {str(e)}") from e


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
                "title": title_result["title"][:50],
                "slide_count": len(title_result["slide_titles"]),
                "ai_model": title_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_success"
        )
        
        return TitleGenerationResponse(
            title=title_result["title"],
            slide_titles=title_result["slide_titles"],
            status="completed"
        )
        
    except Exception as e:
        logger.error(
            message="标题生成失败",
            extra_data={
                "error": str(e),
                "presentation_id": title_request.presentation_id
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"标题生成失败: {str(e)}") from e


@router.post("/image", response_model=dict)
async def generate_image(
    request: Request,
    image_request: ImageGenerationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """生成图片"""
    
    logger.info(
        message="图片生成请求",
        extra_data={
            "prompt": image_request.prompt[:100],
            "ai_model": image_request.ai_model_name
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
            image_request.ai_model_name
        )
        
        # 构建响应格式，包含测试期望的字段
        image_result = {
            "image_url": image_url,
            "prompt": image_request.prompt,
            "model": image_request.ai_model_name,
            "status": "success" if image_url else "no_result"
        }
        
        logger.info(
            message="图片生成成功",
            extra_data={
                "prompt": image_request.prompt[:50],
                "image_url": image_result.get("image_url", "")[:100],
                "ai_model": image_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_success"
        )
        
        return image_result
        
    except Exception as e:
        logger.error(
            message="图片生成失败",
            extra_data={
                "error": str(e),
                "prompt": image_request.prompt[:50]
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"图片生成失败: {str(e)}") from e