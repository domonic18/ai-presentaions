"""
AI生成API接口
提供幻灯片内容生成、大纲生成和图像生成的REST API
"""

import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import ImageGenerationRequest
from app.services.generation import GenerationService

router = APIRouter()
logger = get_logger(__name__)


@router.post("/slides")
async def generate_slides(
    request: Request,
    slides_request: dict,  # 接收前端的SlidesRequest格式
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """生成XML格式的幻灯片内容 - 兼容前端API"""
    generation_service = GenerationService(db)
    
    # 验证请求参数
    required_fields = ["title", "outline", "language"]
    for field in required_fields:
        if field not in slides_request:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required field: {field}"
            )
    
    title = slides_request["title"]
    outline = slides_request["outline"]
    language = slides_request["language"]
    tone = slides_request.get("tone", "professional")
    model = slides_request.get("model")
    
    if not isinstance(outline, list):
        raise HTTPException(
            status_code=422,
            detail="outline must be an array"
        )
    
    logger.info(
        message="XML幻灯片生成请求",
        extra_data={
            "title": title,
            "outline_count": len(outline),
            "language": language,
            "tone": tone,
            "model": model
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slides_xml_generation_request"
    )
    
    try:
        async def generate_stream():
            """流式生成器"""
            try:
                async for chunk in generation_service.generate_slides_xml(
                    user_id=str(current_user.id),
                    title=title,
                    outline=outline,
                    language=language,
                    tone=tone,
                    model=model
                ):
                    yield chunk
                    
            except Exception as e:
                logger.error(
                    message="流式生成XML幻灯片出错",
                    operation="stream_slides_xml_error",
                    exception=e,
                    extra_data={"title": title, "model": model},
                    user_id=str(current_user.id)
                )
                yield f"Error: {str(e)}"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
        
    except Exception as e:
        logger.error(
            message="XML幻灯片生成失败",
            extra_data={
                "error": str(e),
                "title": title,
                "model": model
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slides_xml_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}") from e


@router.post("/outline/markdown")
async def generate_outline_markdown(
    request: Request,
    outline_request: dict,  # 接收前端的OutlineRequest格式
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """生成Markdown格式的大纲 - 兼容前端API"""
    generation_service = GenerationService(db)
    
    # 验证请求参数
    required_fields = ["prompt", "numberOfCards", "language"]
    for field in required_fields:
        if field not in outline_request:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required field: {field}"
            )
    
    prompt = outline_request["prompt"]
    number_of_cards = outline_request["numberOfCards"]
    language = outline_request["language"]
    model = outline_request.get("model")
    
    if not isinstance(number_of_cards, int) or number_of_cards <= 0:
        raise HTTPException(
            status_code=422,
            detail="numberOfCards must be a positive integer"
        )
    
    logger.info(
        message="Markdown大纲生成请求",
        extra_data={
            "prompt": prompt[:100],
            "number_of_cards": number_of_cards,
            "language": language,
            "model": model
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="outline_markdown_generation_request"
    )
    
    try:
        async def generate_stream():
            """流式生成器"""
            try:
                async for chunk in generation_service.generate_outline_markdown(
                    user_id=str(current_user.id),
                    prompt=prompt,
                    number_of_cards=number_of_cards,
                    language=language,
                    model=model
                ):
                    yield chunk
                    
            except Exception as e:
                logger.error(
                    message="流式生成Markdown大纲出错",
                    operation="stream_outline_markdown_error",
                    exception=e,
                    extra_data={"prompt": prompt[:100], "model": model},
                    user_id=str(current_user.id)
                )
                yield f"Error: {str(e)}"
        
        return StreamingResponse(
            generate_stream(),
            media_type="text/plain",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
        
    except Exception as e:
        logger.error(
            message="Markdown大纲生成失败",
            extra_data={
                "error": str(e),
                "prompt": prompt[:100],
                "model": model
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_markdown_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"生成失败: {str(e)}") from e


@router.post("/image")
async def generate_image_api(
    request: Request,
    image_request: dict,  # 接收前端的图像生成请求
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """生成图像 - 兼容前端API"""
    generation_service = GenerationService(db)
    
    # 验证请求参数
    required_fields = ["prompt", "model"]
    for field in required_fields:
        if field not in image_request:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required field: {field}"
            )
    
    # 构建ImageGenerationRequest
    try:
        image_gen_request = ImageGenerationRequest(
            prompt=image_request["prompt"],
            model=image_request["model"],
            width=image_request.get("width", 1024),
            height=image_request.get("height", 768),
            quality=image_request.get("quality", "standard"),
            size=image_request.get("size", "1024x768"),
            theme_prompt=image_request.get("theme_prompt"),
            ai_model_name=image_request.get("ai_model_name", "FLUX.1-schnell")
        )
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid request parameters: {str(e)}"
        ) from e
    
    logger.info(
        message="图像生成请求",
        extra_data={
            "prompt": image_gen_request.prompt[:100],
            "model": image_gen_request.model,
            "width": image_gen_request.width,
            "height": image_gen_request.height
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="image_generation_request"
    )
    
    try:
        result = await generation_service.generate_image(
            user_id=str(current_user.id),
            image_request=image_gen_request
        )
        
        return {
            "success": True,
            "image": {
                "url": result.get("url"),
                "id": result.get("image_id"),
                "prompt": image_gen_request.prompt
            }
        }
        
    except Exception as e:
        logger.error(
            message="图像生成失败",
            extra_data={
                "error": str(e),
                "prompt": image_gen_request.prompt[:100]
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"图像生成失败: {str(e)}") from e