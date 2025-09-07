"""
XML解析服务 - 负责XML内容的解析和幻灯片分片处理
"""

import re
import logging
from typing import List, Dict, Any, Optional

from app.core.logging import get_logger

logger = get_logger(__name__)


class XMLParserError(Exception):
    """XML解析错误"""
    pass


class XMLParserService:
    """XML解析服务 - 负责XML内容的解析和幻灯片分片处理"""
    
    def __init__(self):
        # Updated pattern to capture both the opening SECTION tag with attributes and the content
        self.section_pattern = r'(<SECTION[^>]*>)(.*?)(</SECTION>)'
    
    async def parse_xml_to_slides(
        self, 
        xml_content: str, 
        outline: List[Dict], 
        expected_slides: int
    ) -> List[Dict[str, Any]]:
        """解析XML内容为幻灯片分片"""
        
        try:
            slides = []
            
            # 使用正则表达式提取各个SECTION（现在返回元组：(opening_tag, content, closing_tag)）
            sections = re.findall(self.section_pattern, xml_content, re.DOTALL)
            
            for i, (opening_tag, section_content, closing_tag) in enumerate(sections):
                if i >= expected_slides:
                    break
                
                # 标题处理：从大纲数据获取
                slide_title = self._get_slide_title(outline, i)
                
                # 图片提示词提取
                image_prompt = self._extract_image_prompt(section_content)
                
                # 增强XML格式验证 - 使用完整的SECTION标签（包含布局属性）
                validated_content = self._validate_and_fix_content(section_content, slide_title, i)
                
                # 保留完整的SECTION标签，包括布局属性
                full_section_content = f"{opening_tag}{validated_content}{closing_tag}"
                
                slides.append({
                    "title": slide_title,
                    "content": full_section_content,
                    "image_prompt": image_prompt,
                    "needs_image": bool(image_prompt),  # 如果有图片提示词，就需要图片
                    "slide_index": i
                })
            
            # 如果解析的幻灯片数量不足，补充默认幻灯片
            slides = self._fill_missing_slides(slides, outline, expected_slides)
            
            return slides
            
        except Exception as e:
            logger.error(f"XML解析失败: {e}")
            # 解析失败时创建默认幻灯片
            return self._create_default_slides(outline, expected_slides)
    
    def _get_slide_title(self, outline: List[Dict], index: int) -> str:
        """获取幻灯片标题"""
        if index < len(outline):
            return outline[index].get("title", f"幻灯片 {index + 1}")
        return f"幻灯片 {index + 1}"
    
    def _extract_image_prompt(self, section_content: str) -> Optional[str]:
        """提取图片提示词"""
        if '<IMG query="' in section_content:
            start_idx = section_content.find('<IMG query="') + len('<IMG query="')
            end_idx = section_content.find('"', start_idx)
            if start_idx > 0 and end_idx > start_idx:
                return section_content[start_idx:end_idx].strip()
        return None
    
    def _validate_and_fix_content(self, content: str, title: str, index: int) -> str:
        """验证和修复XML内容"""
        if not content.strip():
            logger.warning(f"第 {index + 1} 页内容为空，使用默认内容")
            return f"<H2>{title}</H2><P>内容生成中...</P>"
        return content
    
    def _needs_image(self, outline: List[Dict], index: int) -> bool:
        """检查是否需要图片"""
        if index < len(outline):
            return outline[index].get("needs_image", False)
        return False
    
    def _fill_missing_slides(
        self, 
        slides: List[Dict], 
        outline: List[Dict], 
        expected_slides: int
    ) -> List[Dict]:
        """补充缺失的幻灯片"""
        while len(slides) < expected_slides:
            i = len(slides)
            slide_title = self._get_slide_title(outline, i)
            
            slides.append({
                "title": slide_title,
                "content": f"<SECTION layout=\"left\"><H2>{slide_title}</H2><P>内容生成中...</P></SECTION>",
                "image_prompt": None,
                "needs_image": False,
                "slide_index": i
            })
        
        return slides
    
    def _create_default_slides(
        self, 
        outline: List[Dict], 
        expected_slides: int
    ) -> List[Dict]:
        """创建默认幻灯片"""
        slides = []
        for i in range(expected_slides):
            slide_title = self._get_slide_title(outline, i)
            slides.append({
                "title": slide_title,
                "content": f"<SECTION layout=\"left\"><H2>{slide_title}</H2><P>内容生成中...</P></SECTION>",
                "image_prompt": None,
                "needs_image": False,
                "slide_index": i
            })
        return slides