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
from app.services.generation import GenerationService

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
    generation_service = GenerationService(db)
    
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
        result = await generation_service.create_presentation_and_generate(
            user_id=current_user.id,
            generation_request=generation_request
        )
        
        return GenerationResponse(
            presentation_id=result["presentation_id"],
            session_token=result["session_token"],
            status=result["status"]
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
    
    generation_service = GenerationService(db)
    
    async def generate_stream():
        """流式生成器"""
        try:
            # 构建生成请求（从演示文稿信息中获取）
            generation_request = GenerationRequest(
                title="",  # 将由service从演示文稿中获取
                input_content=f"生成专业幻灯片演示",
                slide_count=8,  # 默认8页
                theme="professional",
                language="zh-CN",
                ai_model_name=ai_model_name or "GPT-4o"
            )
            
            # 开始流式生成
            async for event in generation_service.stream_generate_content(
                presentation_id=presentation_id,
                user_id=current_user.id,
                generation_request=generation_request,
                ai_model_name=ai_model_name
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
    generation_service = GenerationService(db)
    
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
        # 使用统一的GenerationService
        result = await generation_service.generate_outline(
            user_id=current_user.id,
            generation_request=generation_request
        )
        
        logger.info(
            message="大纲生成成功",
            extra_data={
                "title": generation_request.title,
                "outline_count": result.slide_count,
                "slide_count": generation_request.slide_count,
                "ai_model": generation_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_generation_success"
        )
        
        return result
        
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
    generation_service = GenerationService(db)
    
    # 验证请求参数
    if not title_request.presentation_id and not title_request.content:
        raise HTTPException(
            status_code=422, 
            detail="presentation_id 和 content 至少需要提供一个"
        )
    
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
        # 使用统一的GenerationService
        result = await generation_service.generate_title(
            user_id=current_user.id,
            title_request=title_request
        )
        
        logger.info(
            message="标题生成成功",
            extra_data={
                "presentation_id": title_request.presentation_id,
                "title": result.title[:50],
                "slide_count": len(result.slide_titles),
                "ai_model": title_request.ai_model_name
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_success"
        )
        
        return result
        
    except ValueError as e:
        # 参数验证错误
        logger.warning(
            message="标题生成参数错误",
            extra_data={
                "error": str(e),
                "presentation_id": title_request.presentation_id
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="title_generation_validation_error"
        )
        raise HTTPException(status_code=422, detail=str(e)) from e
        
    except HTTPException:
        # 直接传播HTTPException（包含404、403等）
        raise
        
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
    generation_service = GenerationService(db)
    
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
        # 使用统一的GenerationService
        result = await generation_service.generate_image(
            user_id=current_user.id,
            image_request=image_request
        )
        
        # 构建响应格式，包含测试期望的字段
        image_result = {
            **result,
            "status": "success" if result.get("image_url") else "no_result"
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