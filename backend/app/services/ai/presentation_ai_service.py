"""
演示文稿AI服务
重构后的清晰简洁版本
"""

from typing import Dict, Any, List, Optional, AsyncGenerator
from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest
from app.services.common.client import BaseAIClient
from app.services.common.types import StatusEvent, SlideContentEvent, CompleteEvent, ErrorEvent
from app.services.generation.outline_generator import OutlineGenerator
from app.services.generation.slide_generator import SlideGenerator
from app.services.generation.image_generator import ImageGenerator
from app.services.generation.title_generator import TitleGenerator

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
        request: PresentationGenerationRequest,
        presentation_id: str,
        session_token: str,
        ai_model_name: Optional[str] = None,
        presentation_service=None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        流式生成幻灯片内容 - 基于Presenton架构重构
        
        流程：
        1. 准备大纲
        2. 流式生成所有幻灯片内容
        3. 统一生成图片资源
        4. 保存到数据库
        """
        try:
            ai_model_name = ai_model_name or request.ai_model_name or "GPT-4o"
            
            logger.info(
                message="🚀 开始流式生成内容",
                extra_data={
                    "presentation_id": presentation_id,
                    "ai_model_name": ai_model_name,
                    "slide_count": request.slide_count
                },
                operation="stream_generation_start"
            )
            
            # 阶段1：准备大纲
            yield StatusEvent("正在准备大纲...").to_dict()
            outline = await self._prepare_outline(request, ai_model_name)
            
            # 阶段2：流式生成幻灯片内容
            yield StatusEvent("开始生成幻灯片内容...").to_dict()
            slide_models = []
            
            async for slide_data in self._generate_slides_content(request, outline, ai_model_name):
                if slide_data["type"] == "slide_content":
                    slide_models.append(slide_data["slide"])
                    
                    # 流式返回完整的幻灯片内容
                    slide = slide_data["slide"]
                    
                    # 返回标题
                    yield SlideContentEvent(
                        slide_index=slide["slide_index"],
                        element_type="title",
                        content=slide["content"]["title"]
                    ).to_dict()
                    
                    # 返回内容
                    yield SlideContentEvent(
                        slide_index=slide["slide_index"],
                        element_type="content",
                        content=slide["content"]["content"]
                    ).to_dict()
                    
                    # 如果有图片提示词，也返回
                    if slide["content"].get("image_prompt"):
                        yield SlideContentEvent(
                            slide_index=slide["slide_index"],
                            element_type="image_prompt",
                            content=slide["content"]["image_prompt"]
                        ).to_dict()
                    

                        
                elif slide_data["type"] == "status":
                    yield slide_data
            
            # 阶段3：生成图片资源
            if any(slide.get("needs_image", False) for slide in outline):
                yield StatusEvent("正在生成图片资源...").to_dict()
                await self._generate_slide_images(slide_models, request.theme or "professional")
                yield StatusEvent("图片资源生成完成").to_dict()
            
            # 阶段4：保存到数据库
            if presentation_service and slide_models:
                yield StatusEvent("正在保存内容...").to_dict()
                await self._save_slides_to_database(presentation_service, presentation_id, slide_models)
                yield StatusEvent("内容保存完成").to_dict()
            
            yield CompleteEvent().to_dict()
            
        except (ConnectionError, TimeoutError, ValueError) as e:
            logger.error(
                message="流式生成失败",
                extra_data={"presentation_id": presentation_id, "error": str(e)},
                operation="stream_generation_error",
                exception=e
            )
            yield ErrorEvent(f"生成失败: {str(e)}").to_dict()
        except Exception as e:
            logger.critical(
                message="未知错误导致流式生成失败",
                extra_data={"presentation_id": presentation_id, "error": str(e)},
                operation="stream_generation_critical_error",
                exception=e
            )
            yield ErrorEvent("系统内部错误，请联系管理员").to_dict()

    async def _prepare_outline(self, request: PresentationGenerationRequest, ai_model_name: str) -> List[Dict]:
        """准备演示文稿大纲"""
        try:
            if request.outline:
                logger.info(message="使用前端传递的大纲", operation="use_frontend_outline")
                return [item.dict() for item in request.outline]
            else:
                logger.info(message="后端生成大纲", operation="generate_outline")
                return await self.outline_generator.generate(request, ai_model_name)
        except (ValueError, TypeError) as e:
            logger.warning(
                message="大纲生成失败，使用默认大纲",
                extra_data={"error": str(e)},
                operation="outline_fallback"
            )
            # 生成默认大纲
            return [
                {
                    "title": f"幻灯片 {i + 1}",
                    "points": [f"要点 {i + 1}.1", f"要点 {i + 1}.2"],
                    "needs_image": i % 3 == 0  # 每3页生成一张图片
                }
                for i in range(request.slide_count)
            ]

    async def _generate_slides_content(
        self, 
        request: PresentationGenerationRequest, 
        outline: List[Dict], 
        ai_model_name: str
    ) -> AsyncGenerator[Dict, None]:
        """流式生成所有幻灯片内容"""
        slide_models = []
        
        for slide_index, slide_info in enumerate(outline):
            try:
                yield StatusEvent(f"正在生成第 {slide_index + 1} 页内容...").to_dict()
                
                # 生成幻灯片内容
                slide_content = await self._generate_single_slide(
                    request, outline, slide_index, ai_model_name
                )
                
                # 构建幻灯片模型
                slide_model = {
                    "slide_index": slide_index,
                    "layout_type": 1,
                    "content": {
                        "title": slide_content.get("title", slide_info.get("title", f"幻灯片 {slide_index + 1}")),
                        "content": slide_content.get("content", ""),
                        "image_prompt": slide_content.get("image_prompt")
                    },
                    "styles": {},
                    "image_url": None,
                    "needs_image": slide_info.get("needs_image", False)
                }
                
                slide_models.append(slide_model)
                
                yield {
                    "type": "slide_content",
                    "slide": slide_model
                }
                
            except (ConnectionError, TimeoutError) as e:
                logger.warning(
                    message=f"第 {slide_index + 1} 页生成失败，使用默认内容",
                    extra_data={"slide_index": slide_index, "error": str(e)},
                    operation="slide_generation_fallback"
                )
                
                # 使用默认内容
                default_slide = {
                    "slide_index": slide_index,
                    "layout_type": 1,
                    "content": {
                        "title": slide_info.get("title", f"幻灯片 {slide_index + 1}"),
                        "content": f"这是第 {slide_index + 1} 页的默认内容。由于AI生成失败，我们为您提供了基础内容框架，您可以根据需要进行编辑和完善。",
                        "image_prompt": None
                    },
                    "styles": {},
                    "image_url": None,
                    "needs_image": False
                }
                
                slide_models.append(default_slide)
                yield {"type": "slide_content", "slide": default_slide}

    async def _generate_single_slide(
        self, 
        request: PresentationGenerationRequest, 
        outline: List[Dict], 
        slide_index: int, 
        ai_model_name: str
    ) -> Dict:
        """生成单张幻灯片内容"""
        try:
            return await self.slide_generator.generate_slide_content(
                request, outline, slide_index, ai_model_name
            )
        except (ConnectionError, TimeoutError) as e:
            logger.warning(
                message="单页内容生成失败",
                extra_data={"slide_index": slide_index, "error": str(e)},
                operation="single_slide_generation_error"
            )
            return {"content": f"第 {slide_index + 1} 页内容生成中遇到问题，请稍后重试。"}

    async def _generate_slide_images(self, slide_models: List[Dict], theme: str) -> None:
        """统一生成所有需要图片的幻灯片图片"""
        
        for slide_model in slide_models:
            if slide_model.get("needs_image", False):
                try:
                    # 生成图片提示词
                    image_prompt = slide_model["content"]["title"]
                    
                    # 异步生成图片
                    image_url = await self.image_generator.generate_image(
                        image_prompt,
                        "dall-e-3",  # 默认图像模型
                        theme_prompt=f"{theme} presentation style"
                    )
                    
                    if image_url:
                        slide_model["image_url"] = image_url
                        slide_model["content"]["image_url"] = image_url
                        
                except (ConnectionError, TimeoutError) as e:
                    logger.warning(
                        message=f"第 {slide_model['slide_index'] + 1} 页图片生成失败",
                        extra_data={
                            "slide_index": slide_model["slide_index"],
                            "error": str(e)
                        },
                        operation="image_generation_warning"
                    )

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
        request: PresentationGenerationRequest,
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