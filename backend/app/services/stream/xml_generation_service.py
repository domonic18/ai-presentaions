"""
XML生成服务 - 负责演示文稿XML内容的生成
"""

from typing import List, Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.schemas.presentation import PresentationGenerationRequest

logger = get_logger(__name__)


class XMLGenerationError(Exception):
    """XML生成错误"""
    pass


class XMLGenerationService:
    """XML生成服务 - 负责演示文稿XML内容的生成"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def generate_full_presentation_xml(
        self, 
        request: PresentationGenerationRequest, 
        user_id: str
    ) -> str:
        """批量生成完整XML演示文稿 - 单次AI交互"""
        
        try:
            from app.services.generation.service import GenerationService
            
            # 初始化生成服务
            generation_service = GenerationService(self.db)
            
            # 准备大纲数据
            outline_items = self._prepare_outline_items(request)
            
            # 使用GenerationService的generate_slides_xml方法生成完整XML
            xml_content = ""
            async for chunk in generation_service.generate_slides_xml(
                user_id=user_id,
                title=request.title or "演示文稿",
                outline=[item.get("points", [""])[0] for item in outline_items],
                language=request.language or "zh",
                tone=request.tone or "professional",
                model=request.model
            ):
                xml_content += chunk
            
            return xml_content
            
        except Exception as e:
            logger.error(
                message="批量生成XML失败",
                extra_data={"error": str(e)},
                user_id=user_id,
                operation="batch_xml_generation_error"
            )
            # 批量生成失败时抛出异常，由上层统一处理
            raise XMLGenerationError(f"批量生成演示文稿失败: {str(e)}") from e
    
    def _prepare_outline_items(self, request: PresentationGenerationRequest) -> List[Dict]:
        """准备大纲数据"""
        outline_items = []
        for i, outline_text in enumerate(request.outline or []):
            outline_items.append({
                "title": f"幻灯片 {i + 1}",
                "points": [outline_text],
                "needs_image": i % 3 == 0  # 每3页需要一张图片
            })
        return outline_items