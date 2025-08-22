"""
AI生成API接口
提供幻灯片内容生成、大纲生成的REST API
"""
from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.core.deps import get_current_user
from app.core.logging import get_logger
from app.models.user import User
from types import SimpleNamespace
from app.services.presentation.ai.outline_generator import OutlineGenerator
from app.services.presentation.ai.slide_generator import SlideGenerator

router = APIRouter()
logger = get_logger(__name__)


@router.post("/slides")
async def generate_slides(
    request: Request,
    slides_request: dict,  # 接收前端的SlidesRequest格式
    current_user: User = Depends(get_current_user),
):
    """生成XML格式的幻灯片内容 - 兼容前端API（改用新的presentation生成器）"""
    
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
    
    slide_generator = SlideGenerator()

    def _to_xml_fragment(slide_index: int, content: Dict[str, Any]) -> str:
        title_text = content.get("title", f"幻灯片 {slide_index + 1}")
        body_text = content.get("content", "")
        return (
            f"<slide index=\"{slide_index}\">\n"
            f"  <title>{title_text}</title>\n"
            f"  <content>{body_text}</content>\n"
            f"</slide>\n\n"
        )

    try:
        async def generate_stream():
            """流式生成器：逐张生成并以简单XML片段输出"""
            try:
                request_obj = SimpleNamespace(
                    title=title,
                    outline=outline,
                    slide_count=len(outline),
                    language=language,
                    tone=tone,
                    model=model,
                )

                for slide_index in range(len(outline)):
                    slide_content = await slide_generator.generate_slide_content(
                        request=request_obj, outline=[{"title": t, "points": []} if isinstance(t, str) else t for t in outline], slide_index=slide_index, model_name=model
                    )
                    yield _to_xml_fragment(slide_index, slide_content)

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
):
    """生成Markdown格式的大纲 - 兼容前端API（改用新的 OutlineGenerator）"""
    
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
    
    outline_generator = OutlineGenerator()

    def _to_markdown_section(item: Dict[str, Any]) -> str:
        title_text = item.get("title", "").strip()
        points = item.get("points", []) or []
        lines: List[str] = []
        if title_text:
            lines.append(f"# {title_text}\n")
        for p in points:
            if isinstance(p, str) and p.strip():
                lines.append(f"- {p.strip()}\n")
        lines.append("\n")
        return "".join(lines)

    try:
        async def generate_stream():
            """流式生成器：逐条大纲以Markdown片段输出"""
            try:
                request_obj = SimpleNamespace(
                    title=prompt,
                    outline=[],
                    slide_count=number_of_cards,
                    language=language,
                    tone="professional",
                    model=model,
                )

                outline_items = await outline_generator.generate(request_obj, model_name=model)
                for item in outline_items:
                    yield _to_markdown_section(item)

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


