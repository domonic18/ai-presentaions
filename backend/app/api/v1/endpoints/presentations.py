"""
幻灯片管理API接口
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Path
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.presentation import (
    PresentationCreate,
    PresentationListResponse,
    PresentationResponse,
    PresentationDetailResponse,
    PresentationDetailInfo,
    SlideDetailInfo,
    PaginationInfo,
    GenerationRequest,
    GenerationResponse,
)
from app.services.presentation import PresentationService
from app.services.ai import PresentationAIService
from app.services.generation import session_manager
from app.utils.logging_utils import log_user_action

router = APIRouter()
logger = get_logger(__name__)


@router.get("", response_model=PresentationListResponse)
async def get_presentations(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationListResponse:
    """获取用户的幻灯片列表"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取幻灯片列表",
        extra_data={
            "page": page,
            "limit": limit,
            "search": search
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_list"
    )
    
    presentations, total = await presentation_service.get_user_presentations(
        user_id=current_user.id,
        page=page,
        size=limit,
        search=search
    )
    
    # 在API层进行ORM到Pydantic的转换
    presentation_responses = []
    for p in presentations:
        # 获取幻灯片数量
        slides = await presentation_service.get_slides(str(p.id))
        slide_count = len(slides)
        
        presentation_responses.append(PresentationResponse(
            id=str(p.id),
            title=p.title,
            description=p.description or "",
            theme_id=p.theme_id,
            user_id=str(p.user_id),
            slide_count=slide_count,
            is_public=p.is_public,
            created_at=p.created_at,
            updated_at=p.updated_at
        ))
    
    # 构建分页信息
    total_pages = (total + limit - 1) // limit
    pagination = PaginationInfo(
        page=page,
        limit=limit,
        total=total,
        total_pages=total_pages
    )
    
    log_user_action(
        action="查看幻灯片列表",
        user_id=str(current_user.id),
        details={
            "total_count": total,
            "page": page,
            "limit": limit,
            "search": search
        },
        request=request
    )
    
    return PresentationListResponse(
        data=presentation_responses,
        pagination=pagination
    )


@router.get("/{presentation_id}", response_model=PresentationDetailResponse)
async def get_presentation(
    request: Request,
    presentation_id: str = Path(..., description="演示文稿ID"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationDetailResponse:
    """获取演示文稿详情"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="获取幻灯片详情",
        extra_data={"presentation_id": presentation_id},
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_detail"
    )
    
    # 获取演示文稿和幻灯片
    result = await presentation_service.get_presentation_with_slides(
        presentation_id=presentation_id,
        user_id=current_user.id
    )
    
    if not result:
        logger.warning(
            message="演示文稿不存在或无权访问",
            extra_data={"presentation_id": presentation_id},
            user_id=str(current_user.id),
            request_id=getattr(request.state, "request_id", None),
            operation="presentation_detail_not_found"
        )
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    presentation, slides = result
    
    # 构建theme_settings（如果有theme_id的话，目前先返回简单的结构）
    theme_settings = None
    if presentation.theme_id:
        theme_settings = {
            "name": presentation.theme_id,
            "colors": {
                "primary": "#4339e6",
                "secondary": "#f5f7fb"
            }
        }
    
    # 构建响应数据
    presentation_detail = PresentationDetailInfo(
        id=str(presentation.id),
        title=presentation.title,
        description=presentation.description or "",
        theme_settings=theme_settings,
        created_at=presentation.created_at,
        updated_at=presentation.updated_at
    )
    
    slide_details = [
        SlideDetailInfo(
            id=str(slide.id),
            slide_index=slide.slide_index,
            layout_type=slide.layout_type,
            content=slide.content or {},
            styles=slide.styles or {}
        )
        for slide in slides
    ]
    
    log_user_action(
        action="查看幻灯片详情",
        user_id=str(current_user.id),
        details={
            "presentation_id": presentation_id,
            "title": presentation.title,
            "slides_count": len(slides)
        },
        request=request
    )
    
    logger.info(
        message="幻灯片详情获取成功",
        extra_data={
            "presentation_id": presentation_id,
            "slides_count": len(slides)
        },
        user_id=str(current_user.id),
        request_id=getattr(request.state, "request_id", None),
        operation="presentation_detail_success"
    )
    
    return PresentationDetailResponse(
        presentation=presentation_detail,
        slides=slide_details
    )


@router.post("", response_model=PresentationResponse, status_code=201)
async def create_presentation(
    req: Request,
    request: PresentationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PresentationResponse:
    """创建新的幻灯片"""
    presentation_service = PresentationService(db)
    
    logger.info(
        message="创建幻灯片请求",
        extra_data={
            "title": request.title,
            "description": request.description,
            "theme_id": request.theme_id
        },
        user_id=str(current_user.id),
        request_id=getattr(req.state, "request_id", None),
        operation="presentation_create_attempt"
    )
    
    try:
        # 服务层现在返回ORM模型
        presentation = await presentation_service.create_presentation(
            user_id=current_user.id,
            title=request.title,
            description=request.description,
            theme_id=request.theme_id
        )
        
        # 在API层进行ORM到Pydantic的转换
        presentation_response = PresentationResponse(
            id=str(presentation.id),
            title=presentation.title,
            description=presentation.description or "",
            theme_id=presentation.theme_id,
            user_id=str(presentation.user_id),
            slide_count=0,  # 新创建的演示文稿默认没有幻灯片
            is_public=presentation.is_public,
            created_at=presentation.created_at,
            updated_at=presentation.updated_at
        )
        
        log_user_action(
            action="创建幻灯片",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "title": presentation.title,
                "theme_id": presentation.theme_id
            },
            request=req
        )
        
        logger.info(
            message="幻灯片创建成功",
            extra_data={
                "presentation_id": str(presentation.id),
                "title": presentation.title
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_create_success"
        )
        
        return presentation_response
    except ValueError as e:
        logger.warning(
            message="创建幻灯片失败",
            extra_data={
                "title": request.title,
                "error": str(e)
            },
            user_id=str(current_user.id),
            request_id=getattr(req.state, "request_id", None),
            operation="presentation_create_failed"
        )
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/generate", response_model=GenerationResponse)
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
            description=generation_request.description,
            theme_id=generation_request.theme
        )
        
        # 创建生成会话
        session = await session_manager.create_session(
            presentation_id=str(presentation.id),
            user_id=str(current_user.id)
        )
        
        log_user_action(
            action="创建AI生成任务",
            user_id=str(current_user.id),
            details={
                "presentation_id": str(presentation.id),
                "session_token": session.session_token,
                "slide_count": generation_request.slide_count
            },
            request=request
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
        raise HTTPException(status_code=500, detail=f"生成任务创建失败: {str(e)}")


@router.get("/generate/stream")
async def stream_generation(
    presentation_id: str = Query(..., description="演示文稿ID"),
    session_token: str = Query(..., description="会话token"),
    model_name: Optional[str] = Query(None, description="指定使用的模型名称"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """流式生成接口 (SSE)"""
    
    # 验证会话
    session = await session_manager.get_session(session_token)
    if not session or session.user_id != str(current_user.id):
        raise HTTPException(status_code=404, detail="会话不存在或无权访问")
    
    if session.presentation_id != presentation_id:
        raise HTTPException(status_code=400, detail="演示文稿ID与会话不匹配")
    
    # 检查演示文稿权限
    presentation_service = PresentationService(db)
    presentation = await presentation_service.get_by_id(presentation_id)
    if not presentation or str(presentation.user_id) != str(current_user.id):
        raise HTTPException(status_code=404, detail="演示文稿不存在或无权访问")
    
    async def generate_stream():
        """流式生成器"""
        try:
            # 初始化AI服务
            ai_service = PresentationAIService()
            
            # 从会话中获取生成请求参数（这里简化处理，实际应该保存在会话中）
            # 暂时使用默认参数
            from app.schemas.presentation import GenerationRequest, GenerationOptions
            generation_request = GenerationRequest(
                title=presentation.title,
                description=presentation.description or "",
                input_content="示例内容",  # 实际应该从请求参数获取
                slide_count=8,
                theme="default",
                language="zh-CN",
                generation_options=GenerationOptions(
                    include_images=True,
                    include_charts=False,
                    text_model="gpt-4o",
                    image_model="dall-e-3",
                    temperature=0.7
                )
            )
            
            # 开始流式生成
            async for event in ai_service.generate_content_stream(
                generation_request, 
                presentation_id, 
                session_token,
                model_name
            ):
                import json
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                # 更新会话状态
                if event.get("type") == "status":
                    await session_manager.update_session_status(
                        session_token, 
                        "generating", 
                        current_step=event.get("status")
                    )
                
        except Exception as e:
            import json
            logger.error(f"流式生成出错: {str(e)}")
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


@router.get("/generate/status/{session_token}")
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


@router.get("/models")
async def get_available_models(
    current_user: User = Depends(get_current_user),
):
    """获取可用的AI模型列表"""
    from app.core.config import settings
    
    try:
        # 获取模型配置（新的YAML格式）
        text_models = settings.text_models
        image_models = settings.image_models
        embedding_models = settings.embedding_models
        
        # 返回简化的模型信息（不包含敏感的API密钥）
        return {
            "text_models": [
                {
                    "name": model.get("name"),
                    "provider": model.get("provider"),
                    "description": model.get("description"),
                    "enabled": model.get("enabled", True)
                }
                for model in text_models
            ],
            "image_models": [
                {
                    "name": model.get("name"),
                    "provider": model.get("provider"),
                    "description": model.get("description"),
                    "enabled": model.get("enabled", True)
                }
                for model in image_models
            ],
            "embedding_models": [
                {
                    "name": model.get("name"),
                    "provider": model.get("provider"),
                    "description": model.get("description"),
                    "enabled": model.get("enabled", True)
                }
                for model in embedding_models
            ],
            "defaults": settings.model_defaults
        }
    
    except Exception as e:
        logger.error(f"获取模型配置失败: {str(e)}")
        return {
            "text_models": [],
            "image_models": [],
            "embedding_models": [],
            "defaults": {}
        }
 