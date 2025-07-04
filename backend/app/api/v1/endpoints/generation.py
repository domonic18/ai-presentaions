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
            "tone": tone
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="slides_xml_generation_request"
    )
    
    try:
        # 获取异步生成器
        result_generator = generation_service.generate_slides_xml(
            user_id=current_user.id,
            title=title,
            outline=outline,
            language=language,
            tone=tone
        )
        
        # 返回流式响应，兼容前端LangChainAdapter格式
        async def generate_stream():
            async for chunk in result_generator:
                yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
            
            # 在流式响应完成后记录成功日志
            logger.info(
                message="XML幻灯片生成成功",
                extra_data={
                    "title": title,
                    "slide_count": len(outline),
                    "language": language
                },
                user_id=str(current_user.id),
                request_id=getattr(request.state, "request_id", None),
                operation="slides_xml_generation_success"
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
        
    except Exception as e:
        logger.error(
            message="XML幻灯片生成失败",
            extra_data={
                "error": str(e),
                "title": title
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="slides_xml_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"幻灯片生成失败: {str(e)}") from e


@router.post("/outline/markdown")
async def generate_outline_markdown(
    request: Request,
    outline_request: dict,  # 接收前端的OutlineRequest格式
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """生成markdown格式的演示文稿大纲 - 兼容前端API"""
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
    
    logger.info(
        message="Markdown大纲生成请求",
        extra_data={
            "prompt": prompt[:100],  # 只记录前100个字符
            "number_of_cards": number_of_cards,
            "language": language
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="outline_markdown_generation_request"
    )
    
    try:
        # 获取异步生成器
        result_generator = generation_service.generate_outline_markdown(
            user_id=current_user.id,
            prompt=prompt,
            number_of_cards=number_of_cards,
            language=language
        )
        
        # 返回流式响应，兼容前端LangChainAdapter格式
        async def generate_stream():
            async for chunk in result_generator:
                yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
            
            # 在流式响应完成后记录成功日志
            logger.info(
                message="Markdown大纲生成成功",
                extra_data={
                    "prompt": prompt[:50],
                    "number_of_cards": number_of_cards,
                    "language": language
                },
                user_id=str(current_user.id),
                request_id=getattr(request.state, "request_id", None),
                operation="outline_markdown_generation_success"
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
        
    except Exception as e:
        logger.error(
            message="Markdown大纲生成失败",
            extra_data={
                "error": str(e),
                "prompt": prompt[:50]
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="outline_markdown_generation_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"大纲生成失败: {str(e)}") from e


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
    required_fields = ["prompt"]
    for field in required_fields:
        if field not in image_request:
            raise HTTPException(
                status_code=422,
                detail=f"Missing required field: {field}"
            )
    
    prompt = image_request["prompt"]
    model = image_request.get("model", "black-forest-labs/FLUX.1-schnell-Free")
    
    logger.info(
        message="图像生成请求",
        extra_data={
            "prompt": prompt[:100],
            "model": model
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="image_generation_request"
    )
    
    try:
        # 构建ImageGenerationRequest
        from app.schemas.presentation import ImageGenerationRequest
        image_gen_request = ImageGenerationRequest(
            prompt=prompt,
            model_name=model,
            width=1024,
            height=768,
            steps=4 if "schnell" in model else 28,
            n=1
        )
        
        # 使用现有的图像生成服务
        result = await generation_service.generate_image(
            user_id=current_user.id,
            image_request=image_gen_request
        )
        
        logger.info(
            message="图像生成成功",
            extra_data={
                "prompt": prompt[:50],
                "model": model,
                "image_id": result.get("image_id")
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_success"
        )
        
        return {
            "success": True,
            "image": result
        }
        
    except Exception as e:
        logger.error(
            message="图像生成失败",
            extra_data={
                "error": str(e),
                "prompt": prompt[:50]
            },
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="image_generation_failed",
            exception=e
        )
        return {
            "success": False,
            "error": str(e)
        }