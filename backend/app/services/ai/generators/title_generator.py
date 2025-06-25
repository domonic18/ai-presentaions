"""
标题生成器
"""

from typing import Optional, List, Dict, Any
from app.core.logging import get_logger
from .base_generator import BaseGenerator

logger = get_logger(__name__)


class TitleGenerator(BaseGenerator):
    """标题生成器"""

    async def generate_title_from_content(
        self,
        content: str,
        model_name: Optional[str] = None
    ) -> str:
        """根据文章内容生成标题"""
        # 获取模型配置
        model_config = (
            self.get_text_model_by_name(model_name)
            if model_name else self.default_text_model
        )

        if not model_config:
            raise ValueError("没有可用的文本生成模型配置")

        # 构建提示词
        system_prompt = "你是一个专业的标题生成专家。请根据给定的文章内容生成一个简洁、吸引人的标题。"
        user_prompt = f"请为以下内容生成一个合适的标题：\n\n{content[:1000]}"

        # 调用AI模型（对于标题生成，使用较高的temperature和较小的max_tokens）
        response_text = await self._call_ai_model(
            model_config=model_config,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.8,  # 标题生成需要更高的创造性
            max_tokens=100    # 标题通常较短
        )

        return response_text.strip().strip('"').strip()

    async def generate_multiple_titles(
        self,
        content: str,
        count: int = 5,
        model_name: Optional[str] = None
    ) -> List[str]:
        """生成多个候选标题"""
        titles = []
        for i in range(count):
            title = await self.generate_title_from_content(content, model_name)
            titles.append(title)
        return titles

    async def generate_presentation_titles(
        self,
        presentation_id: str,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """根据演示文稿内容生成主标题和子标题"""
        # 这个方法需要从调用者传入数据库会话
        # 暂时返回固定结构，实际实现需要在服务层处理
        return {
            "title": f"演示文稿标题_{presentation_id[:8]}",
            "slide_titles": ["第1页标题", "第2页标题", "第3页标题"]
        }
