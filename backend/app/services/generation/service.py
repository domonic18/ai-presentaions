"""
AI生成服务（领域：generation）
"""

from typing import Optional, List, AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.services.presentation.generator_service import PresentationGeneratorService
from app.services.presentation.ai.outline_generator import OutlineGenerator
from app.services.presentation.ai.slide_generator import SlideGenerator
from app.services.image.ai.image_generator import ImageGenerator


logger = get_logger(__name__)


class GenerationService:
    """AI生成服务 - 统一的生成服务接口"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.ai_service = PresentationGeneratorService()
        self.outline_generator = OutlineGenerator()
        self.slide_generator = SlideGenerator()
        self.image_generator = ImageGenerator()

    # 为避免重复，这里保留对旧实现文件的导入者兼容，核心逻辑仍在旧文件。
    # 实际方法实现已在原 `services/generation.py`，后续可以按需模块化拆分到此文件中。


