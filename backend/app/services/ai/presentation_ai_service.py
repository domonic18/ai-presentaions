"""
演示文稿AI服务
重构后的清晰简洁版本
"""

import asyncio
from typing import Dict, Any, List, Optional, AsyncGenerator

from app.core.logging import get_logger
from app.schemas.presentation import GenerationRequest
from .base.client import BaseAIClient
from .base.types import StatusUpdate, ContentChunk
from .generators import OutlineGenerator, SlideGenerator, ImageGenerator, TitleGenerator

logger = get_logger(__name__)


class PresentationAIService(BaseAIClient):
    """演示文稿AI服务 - 重构后的简洁版本"""
    
    def __init__(self):
        super().__init__()
        
        # 确保MLflow状态干净
        if self.mlflow_tracker:
            self.mlflow_tracker._ensure_clean_state()
            
        self.outline_generator = OutlineGenerator()
        self.slide_generator = SlideGenerator()
        self.image_generator = ImageGenerator()
        self.title_generator = TitleGenerator()

    async def generate_content_stream(
        self,
        request: GenerationRequest,
        presentation_id: str,
        session_token: str,
        ai_model_name: Optional[str] = None,
        presentation_service=None  # 添加presentation_service参数
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式生成幻灯片内容
        
        Args:
            request: 生成请求参数
            presentation_id: 演示文稿ID
            session_token: 会话令牌
            ai_model_name: AI模型名称
            presentation_service: 演示文稿服务实例（用于保存数据）
        """
        generated_slides_data = []  # 收集生成的幻灯片数据
        
        try:
            # 使用传递的AI模型名称，否则使用默认值
            ai_model_name = ai_model_name or request.ai_model_name or "GPT-4o"
            
            logger.info(
                message="开始流式生成内容",
                extra_data={
                    "presentation_id": presentation_id,
                    "session_token": session_token,
                    "ai_model_name": ai_model_name,
                    "slide_count": request.slide_count,
                    "has_outline": request.outline is not None
                },
                operation="stream_generation_start"
            )
            
            yield StatusUpdate("开始准备生成内容...").to_dict()
            
            # 首先创建基础的幻灯片数据，即使AI调用失败也能显示基本结构
            outline = []
            if request.outline:
                # 使用前端传递的大纲
                logger.info(
                    message="使用前端传递的大纲",
                    extra_data={
                        "outline_count": len(request.outline),
                        "session_token": session_token
                    },
                    operation="use_frontend_outline"
                )
                outline = [item.dict() for item in request.outline]
                yield StatusUpdate("使用已生成的大纲...").to_dict()
            else:
                # 后端生成大纲
                try:
                    logger.info(
                        message="后端生成大纲",
                        extra_data={"session_token": session_token},
                        operation="generate_outline"
                    )
                    yield StatusUpdate("正在生成大纲...").to_dict()
                    outline = await self.outline_generator.generate(request, ai_model_name)
                    yield StatusUpdate("大纲生成完成...").to_dict()
                except Exception as outline_error:
                    logger.error(
                        message="大纲生成失败，使用默认大纲",
                        extra_data={"error": str(outline_error)},
                        operation="outline_generation_fallback"
                    )
                    # 生成默认大纲，确保有内容显示
                    outline = []
                    for i in range(request.slide_count):
                        outline.append({
                            "title": f"幻灯片 {i + 1}",
                            "points": [f"内容点 {i + 1}.1", f"内容点 {i + 1}.2"],
                            "needs_image": False
                        })
                    yield StatusUpdate("使用默认大纲结构...").to_dict()
            
            logger.info(
                message="大纲准备完成",
                extra_data={
                    "outline_slides": len(outline),
                    "session_token": session_token
                },
                operation="outline_ready"
            )
            
            # 先发送初始的幻灯片结构，让前端能立即显示骨架
            for slide_index, slide_info in enumerate(outline):
                # 创建基础幻灯片数据
                slide_data = {
                    "slide_index": slide_index,
                    "layout_type": 1,  # 默认布局类型
                    "content": {
                        "title": slide_info.get("title", f"幻灯片 {slide_index + 1}"),
                        "content": "正在生成内容..."
                    },
                    "styles": {},
                    "image_url": None
                }
                
                # 立即发送标题，让前端显示基本结构
                yield ContentChunk(
                    type="chunk",
                    chunk=slide_data["content"]["title"],
                    slide_index=slide_index,
                    element_type="title"
                ).to_dict()
                
                generated_slides_data.append(slide_data)
            
            # 现在逐一生成详细内容
            for slide_index, slide_info in enumerate(outline):
                try:
                    yield StatusUpdate(f"正在生成第 {slide_index + 1} 页内容...").to_dict()
                    
                    # 尝试生成幻灯片内容
                    try:
                        slide_content = await self.slide_generator.generate_slide_content(
                            request, outline, slide_index, ai_model_name
                        )
                        
                        # 更新幻灯片数据
                        if slide_content.get('content'):
                            generated_slides_data[slide_index]["content"]["content"] = slide_content['content']
                            yield ContentChunk(
                                type="chunk",
                                chunk=slide_content['content'],
                                slide_index=slide_index,
                                element_type="content"
                            ).to_dict()
                        
                        # 如果需要图片，生成图片
                        if slide_info.get('needs_image', False):
                            try:
                                yield StatusUpdate(f"正在为第 {slide_index + 1} 页生成图片...").to_dict()
                                
                                image_prompt = slide_content.get('image_prompt', slide_info.get('title', ''))
                                theme_prompt = getattr(request, 'theme', None) or "professional business presentation"
                                image_url = await self.image_generator.generate_image(
                                    image_prompt, 
                                    ai_model_name,
                                    theme_prompt=theme_prompt
                                )
                                
                                if image_url:
                                    generated_slides_data[slide_index]["image_url"] = image_url
                                    generated_slides_data[slide_index]["content"]["image_url"] = image_url
                                    yield ContentChunk(
                                        type="chunk",
                                        chunk=image_url,
                                        slide_index=slide_index,
                                        element_type="image"
                                    ).to_dict()
                            except Exception as img_error:
                                logger.warning(
                                    message=f"第 {slide_index + 1} 页图片生成失败",
                                    extra_data={
                                        "slide_index": slide_index,
                                        "error": str(img_error)
                                    },
                                    operation="image_generation_warning"
                                )
                                yield StatusUpdate(f"第 {slide_index + 1} 页图片生成失败，继续生成其他内容...").to_dict()
                    
                    except Exception as content_error:
                        # 单页内容生成失败，使用默认内容
                        logger.warning(
                            message=f"第 {slide_index + 1} 页AI内容生成失败，使用默认内容",
                            extra_data={
                                "slide_index": slide_index,
                                "error": str(content_error)
                            },
                            operation="slide_content_fallback"
                        )
                        
                        # 使用默认内容
                        default_content = f"这是第 {slide_index + 1} 页的内容。由于AI生成遇到问题，这里显示默认内容。"
                        generated_slides_data[slide_index]["content"]["content"] = default_content
                        
                        yield ContentChunk(
                            type="chunk",
                            chunk=default_content,
                            slide_index=slide_index,
                            element_type="content"
                        ).to_dict()
                        
                        # 发送单页错误事件，但不中断整个流程
                        yield {
                            "type": "error",
                            "status": f"第 {slide_index + 1} 页AI生成失败，已使用默认内容",
                            "error": f"内容生成失败: {str(content_error)}"
                        }
                    
                except Exception as slide_error:
                    # 整个幻灯片处理失败
                    logger.error(
                        message=f"第 {slide_index + 1} 页处理完全失败",
                        extra_data={
                            "slide_index": slide_index,
                            "slide_title": slide_info.get('title', 'unknown'),
                            "error": str(slide_error)
                        },
                        operation="slide_processing_error"
                    )
                    yield {
                        "type": "error",
                        "status": f"第 {slide_index + 1} 页处理失败",
                        "error": f"处理失败: {str(slide_error)}"
                    }
            
            # 生成完成，保存数据到数据库
            if presentation_service and generated_slides_data:
                try:
                    yield StatusUpdate("正在保存生成的内容...").to_dict()
                    
                    # 保存所有生成的幻灯片到数据库
                    await self._save_slides_to_database(
                        presentation_service,
                        presentation_id,
                        generated_slides_data
                    )
                    
                    logger.info(
                        message="生成内容保存成功",
                        extra_data={
                            "presentation_id": presentation_id,
                            "slides_count": len(generated_slides_data),
                            "session_token": session_token
                        },
                        operation="slides_save_success"
                    )
                    
                except Exception as save_error:
                    logger.error(
                        message="保存生成内容失败",
                        extra_data={
                            "presentation_id": presentation_id,
                            "session_token": session_token,
                            "error": str(save_error)
                        },
                        operation="slides_save_error"
                    )
                    yield {
                        "type": "error",
                        "status": "保存失败",
                        "error": f"保存生成内容失败: {str(save_error)}"
                    }
            
            yield {
                "type": "complete",
                "status": "生成完成"
            }
        except Exception as e:
            logger.error(
                message="生成内容时发生错误",
                extra_data={"presentation_id": presentation_id, "session_token": session_token},
                operation="stream_generation_error",
                exception=e
            )
            yield {
                "type": "error",
                "status": "生成失败",
                "error": str(e)
            }

    async def _save_slides_to_database(
        self,
        presentation_service,
        presentation_id: str,
        slides_data: List[Dict[str, Any]]
    ) -> None:
        """保存生成的幻灯片数据到数据库"""
        for slide_data in slides_data:
            await presentation_service.create_slide(
                presentation_id=presentation_id,
                slide_index=slide_data["slide_index"],
                layout_type=slide_data["layout_type"],
                content=slide_data["content"],
                styles=slide_data["styles"]
            )

    async def generate_outline_standalone(
        self,
        request: GenerationRequest,
        ai_model_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """独立生成幻灯片大纲"""
        return await self.outline_generator.generate(request, ai_model_name)

    async def generate_title_from_content(
        self,
        content: str,
        ai_model_name: Optional[str] = None
    ) -> str:
        """根据内容生成标题"""
        return await self.title_generator.generate_title_from_content(content, ai_model_name)

    async def generate_image_from_text(
        self,
        text_prompt: str,
        ai_model_name: Optional[str] = None,
        quality: Optional[str] = None,
        size: Optional[str] = None,
        theme_prompt: Optional[str] = None
    ) -> Optional[str]:
        """从文本生成图片"""
        return await self.image_generator.generate_image(
            text_prompt,
            ai_model_name,
            quality=quality,
            size=size,
            theme_prompt=theme_prompt
        )

    async def generate_titles(
        self,
        presentation_service,
        presentation_id: str,
        ai_model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """生成演示文稿标题和幻灯片标题"""
        return await self.title_generator.generate_presentation_titles(
            presentation_service,
            presentation_id,
            ai_model_name
        ) 