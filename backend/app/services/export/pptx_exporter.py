"""
PPTX导出器服务 - 修复版本
将演示文稿内容转换为PPTX文件，正确处理PlateSlide结构和主题配置
"""
import os
import re
import json
import uuid
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
try:
    from lxml.etree import fromstring, tostring
except ImportError:
    # 如果lxml不可用，定义空的函数
    def fromstring(data):
        return None
    def tostring(data):
        return b""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_PARAGRAPH_ALIGNMENT
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.dml.color import RGBColor
from pptx.shapes.autoshape import Shape
from pptx.slide import Slide
from pptx.text.text import _Paragraph, TextFrame, Font, _Run
from pptx.chart.data import ChartData
from pptx.chart.chart import Chart
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

from app.core.config import settings
from app.core.logging import get_logger
from app.models.presentation import Presentation as PresentationModel
from app.services.image_storage_service import image_storage_service

logger = get_logger(__name__)

# 常量定义
BLANK_SLIDE_LAYOUT = 6
DEFAULT_SLIDE_WIDTH = Pt(1280)  # 16:9比例
DEFAULT_SLIDE_HEIGHT = Pt(720)


class PptxExporter:
    """修复版PPTX导出器 - 正确处理PlateSlide结构"""
    
    def __init__(self):
        # 使用配置中的export目录
        self.export_dir = Path(settings.export_dir)
        self.export_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger
        self._ppt = None
        self._slide_fill = None
        
    def export_presentation(
        self, 
        presentation: PresentationModel, 
        theme_config: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        导出演示文稿为PPTX文件
        
        Args:
            presentation: 演示文稿模型
            theme_config: 主题配置
            
        Returns:
            str: 生成的PPTX文件路径
        """
        try:
            title = presentation.base.title if presentation.base else "未知标题"
            self.logger.info(
                "开始PPTX导出", 
                extra_data={
                    "presentation_id": presentation.id,
                    "title": title
                }
            )
            
            # 创建PPTX演示文稿
            self._ppt = Presentation()
            self._ppt.slide_width = DEFAULT_SLIDE_WIDTH
            self._ppt.slide_height = DEFAULT_SLIDE_HEIGHT
            
            # 解析演示文稿内容
            content_data = self._parse_presentation_content(presentation.content)
            
            # 获取主题配置
            theme = self._get_theme_config(theme_config)
            
            # 设置背景颜色
            background_color = theme.get("background_color", "#FFFFFF")
            if background_color.startswith("#"):
                background_color = background_color[1:]
            self._slide_fill = {"color": background_color}
            
            self.logger.info(
                "使用主题配置",
                extra_data={
                    "background_color": background_color,
                    "primary_color": theme.get("primary_color", "#000000"),
                    "title_font_size": theme.get("title_font_size", 32),
                    "content_font_size": theme.get("content_font_size", 18)
                }
            )
            
            # 创建幻灯片
            slides_data = content_data.get('slides', [])
            if slides_data and isinstance(slides_data, list):
                for slide_data in slides_data:
                    self._add_and_populate_slide(slide_data, theme)
            else:
                # 如果没有幻灯片，创建一个标题页
                self._create_title_slide(title, theme)
            
            # 保存文件
            filename = f"{title}_{presentation.id}.pptx"
            filename = self._sanitize_filename(filename)
            file_path = os.path.join(self.export_dir, filename)
            
            self._ppt.save(file_path)
            
            self.logger.info(
                "PPTX导出成功", 
                extra_data={
                    "presentation_id": presentation.id,
                    "file_path": file_path,
                    "file_size": os.path.getsize(file_path),
                    "slides_count": len(slides_data) if slides_data else 1
                }
            )
            
            return file_path
            
        except Exception as e:
            title = presentation.base.title if presentation.base else "未知标题"
            self.logger.error(
                "PPTX导出失败",
                extra_data={
                    "presentation_id": presentation.id,
                    "title": title,
                    "exception_type": type(e).__name__,
                    "exception_message": str(e)
                },
                exception=e
            )
            raise e
    
    def _add_and_populate_slide(self, slide_data: Dict[str, Any], theme: Dict[str, Any]):
        """添加并填充幻灯片 - 处理PlateSlide结构"""
        slide = self._ppt.slides.add_slide(self._ppt.slide_layouts[BLANK_SLIDE_LAYOUT])
        
        # 应用背景填充
        if self._slide_fill:
            try:
                background = slide.background
                background.fill.solid()
                color = self._slide_fill.get("color", "FFFFFF")
                background.fill.fore_color.rgb = RGBColor.from_string(color)
                self.logger.debug(f"应用背景颜色: {color}")
            except Exception as e:
                self.logger.warning(f"应用背景颜色失败: {e}")
        
        # 处理PlateSlide结构
        content = slide_data.get('content', [])
        layout_type = slide_data.get('layoutType', 'vertical')
        alignment = slide_data.get('alignment', 'center')
        
        # 处理根图片
        root_image = slide_data.get('rootImage')
        if root_image and layout_type:
            self._add_root_image(slide, root_image, layout_type, theme)
        
        # 根据布局类型处理内容
        if layout_type == 'left':
            self._process_left_layout(slide, content, theme)
        elif layout_type == 'right':
            self._process_right_layout(slide, content, theme)
        else:
            # vertical 或其他布局
            self._process_vertical_layout(slide, content, theme, alignment)
    
    def _add_root_image(self, slide: Slide, root_image: Dict[str, Any], layout_type: str, theme: Dict[str, Any]):
        """添加根图片 - 支持本地和远程图片"""
        try:
            image_url = root_image.get('url')
            if not image_url:
                return
            
            # 获取实际的图片路径
            actual_image_path = self._resolve_image_path(image_url)
            if not actual_image_path:
                return
            
            # 计算图片位置和大小
            if layout_type == 'left':
                # 图片在右侧
                x = DEFAULT_SLIDE_WIDTH * 0.6
                y = Pt(80)
                width = DEFAULT_SLIDE_WIDTH * 0.35
                height = DEFAULT_SLIDE_HEIGHT * 0.6
            elif layout_type == 'right':
                # 图片在左侧
                x = Pt(40)
                y = Pt(80)
                width = DEFAULT_SLIDE_WIDTH * 0.35
                height = DEFAULT_SLIDE_HEIGHT * 0.6
            else:
                # 图片在底部中央
                x = DEFAULT_SLIDE_WIDTH * 0.25
                y = DEFAULT_SLIDE_HEIGHT * 0.6
                width = DEFAULT_SLIDE_WIDTH * 0.5
                height = DEFAULT_SLIDE_HEIGHT * 0.3
            
            slide.shapes.add_picture(actual_image_path, x, y, width, height)
            self.logger.debug(f"成功添加根图片: {actual_image_path}")
            
        except Exception as e:
            self.logger.warning(f"添加根图片失败: {e}")
    
    def _process_vertical_layout(self, slide: Slide, content: List[Dict], theme: Dict, alignment: str):
        """处理垂直布局"""
        y_position = Pt(80)
        margin = Pt(60)
        
        for item in content:
            y_position = self._process_plate_node(slide, item, theme, y_position, margin, alignment)
    
    def _process_left_layout(self, slide: Slide, content: List[Dict], theme: Dict):
        """处理左对齐布局 - 内容在左侧"""
        y_position = Pt(80)
        margin = Pt(60)
        # 左侧布局时，内容宽度为60%
        width = DEFAULT_SLIDE_WIDTH * 0.5
        
        for item in content:
            y_position = self._process_plate_node_with_width(slide, item, theme, y_position, margin, width)
    
    def _process_right_layout(self, slide: Slide, content: List[Dict], theme: Dict):
        """处理右对齐布局 - 内容在右侧"""
        y_position = Pt(80)
        # 右侧布局时，内容从40%位置开始
        margin = DEFAULT_SLIDE_WIDTH * 0.4
        width = DEFAULT_SLIDE_WIDTH * 0.5
        
        for item in content:
            y_position = self._process_plate_node_with_width(slide, item, theme, y_position, margin, width)
    
    def _process_plate_node(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt, 
        alignment: str = 'center'
    ) -> Pt:
        """处理PlateNode节点"""
        node_type = node.get('type', '')
        
        if node_type in ['h1', 'h2', 'h3']:
            level = int(node_type[1])
            return self._add_heading_from_plate(slide, node, theme, y_position, margin, level, alignment)
        elif node_type == 'p':
            return self._add_paragraph_from_plate(slide, node, theme, y_position, margin, alignment)
        elif node_type == 'image':
            return self._add_image_from_plate(slide, node, theme, y_position, margin)
        elif node_type == 'columns':
            return self._add_columns_from_plate(slide, node, theme, y_position, margin)
        elif node_type == 'bullets':
            return self._add_bullets_from_plate(slide, node, theme, y_position, margin)
        elif node_type == 'icons':
            return self._add_icons_from_plate(slide, node, theme, y_position, margin)
        elif node_type == 'chart':
            return self._add_chart_from_plate(slide, node, theme, y_position, margin)
        else:
            # 处理未知类型或容器类型
            children = node.get('children', [])
            for child in children:
                y_position = self._process_plate_node(slide, child, theme, y_position, margin, alignment)
            return y_position
    
    def _process_plate_node_with_width(
        self,
        slide: Slide,
        node: Dict,
        theme: Dict,
        y_position: Pt,
        x_position: Pt,
        width: Pt
    ) -> Pt:
        """在指定位置和宽度处理PlateNode节点"""
        node_type = node.get('type', '')
        
        if node_type in ['h1', 'h2', 'h3']:
            level = int(node_type[1])
            text = self._extract_text_from_plate_children(node.get('children', []))
            if text:
                font_sizes = {1: 32, 2: 28, 3: 24}
                font_size = font_sizes.get(level, 20)
                
                textbox = self._add_textbox(slide, x_position, y_position, width, Pt(font_size + 20), theme)
                
                paragraph_data = {
                    "text": text,
                    "font": {
                        "size": font_size,
                        "bold": True,
                        "color": theme.get("primary_color", "#000000").replace("#", "")
                    }
                }
                
                self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                return y_position + Pt(font_size + 30)
        
        elif node_type == 'p':
            text = self._extract_text_from_plate_children(node.get('children', []))
            if text:
                font_size = theme.get("content_font_size", 18)
                textbox = self._add_textbox(slide, x_position, y_position, width, Pt(font_size + 20), theme)
                
                paragraph_data = {
                    "text": text,
                    "font": {
                        "size": font_size,
                        "color": theme.get("primary_color", "#000000").replace("#", "")
                    }
                }
                
                self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                return y_position + Pt(font_size + 25)
        
        # 处理子节点
        children = node.get('children', [])
        for child in children:
            y_position = self._process_plate_node_with_width(slide, child, theme, y_position, x_position, width)
        
        return y_position
    
    def _add_heading_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt, 
        level: int = 1,
        alignment: str = 'center'
    ) -> Pt:
        """从PlateNode添加标题"""
        text = self._extract_text_from_plate_children(node.get('children', []))
        if not text:
            return y_position
        
        font_sizes = {1: 32, 2: 28, 3: 24}
        font_size = font_sizes.get(level, 20)
        
        textbox = self._add_textbox(
            slide, 
            margin, y_position, 
            DEFAULT_SLIDE_WIDTH - 2 * margin, Pt(font_size + 20),
            theme
        )
        
        paragraph_data = {
            "text": text,
            "font": {
                "size": font_size,
                "bold": True,
                "color": theme.get("primary_color", "#000000").replace("#", "")
            },
            "alignment": alignment
        }
        
        self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
        
        return y_position + Pt(font_size + 30)
    
    def _add_paragraph_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt,
        alignment: str = 'center'
    ) -> Pt:
        """从PlateNode添加段落"""
        text = self._extract_text_from_plate_children(node.get('children', []))
        if not text:
            return y_position
        
        font_size = theme.get("content_font_size", 18)
        
        textbox = self._add_textbox(
            slide,
            margin, y_position,
            DEFAULT_SLIDE_WIDTH - 2 * margin, Pt(font_size + 20),
            theme
        )
        
        paragraph_data = {
            "text": text,
            "font": {
                "size": font_size,
                "color": theme.get("primary_color", "#000000").replace("#", "")
            },
            "alignment": alignment
        }
        
        self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
        
        return y_position + Pt(font_size + 25)
    
    def _add_image_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """从PlateNode添加图片 - 支持本地和远程图片"""
        try:
            image_url = node.get('url')
            if not image_url:
                return y_position
            
            # 获取实际的图片路径
            actual_image_path = self._resolve_image_path(image_url)
            if not actual_image_path:
                return y_position
            
            width = DEFAULT_SLIDE_WIDTH - 2 * margin
            height = Pt(300)  # 默认图片高度
            
            slide.shapes.add_picture(actual_image_path, margin, y_position, width, height)
            self.logger.debug(f"成功添加内容图片: {actual_image_path}")
            return y_position + height + Pt(20)
            
        except Exception as e:
            self.logger.warning(f"添加图片失败: {e}")
        
        return y_position
    
    def _add_columns_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """从PlateNode添加列布局"""
        children = node.get('children', [])
        columns = [child for child in children if child.get('type') == 'column-item']
        
        if not columns:
            return y_position
        
        # 计算列宽
        total_width = DEFAULT_SLIDE_WIDTH - 2 * margin
        column_width = total_width / len(columns)
        column_spacing = Pt(20)
        
        current_x = margin
        max_height = 0
        
        for column in columns:
            column_y = y_position
            column_children = column.get('children', [])
            
            for child in column_children:
                column_y = self._process_plate_node_with_width(
                    slide, child, theme, column_y, current_x, column_width - column_spacing
                )
            
            max_height = max(max_height, column_y - y_position)
            current_x += column_width
        
        return y_position + max_height + Pt(20)
    
    def _add_bullets_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """从PlateNode添加项目符号"""
        children = node.get('children', [])
        bullet_margin = margin + Pt(20)
        
        for bullet_item in children:
            if bullet_item.get('type') == 'bullet':
                text = self._extract_text_from_plate_children(bullet_item.get('children', []))
                if text:
                    font_size = theme.get("content_font_size", 18)
                    textbox = self._add_textbox(
                        slide,
                        bullet_margin, y_position,
                        DEFAULT_SLIDE_WIDTH - 2 * bullet_margin, Pt(font_size + 10),
                        theme
                    )
                    
                    # 添加项目符号
                    bullet_text = f"• {text}"
                    paragraph_data = {
                        "text": bullet_text,
                        "font": {
                            "size": font_size,
                            "color": theme.get("primary_color", "#000000").replace("#", "")
                        }
                    }
                    
                    self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                    y_position += Pt(font_size + 15)
        
        return y_position + Pt(10)
    
    def _add_icons_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """从PlateNode添加图标组"""
        children = node.get('children', [])
        
        # 简化为文本列表处理
        for icon_item in children:
            if icon_item.get('type') == 'icon-item':
                text = self._extract_text_from_plate_children(icon_item.get('children', []))
                if text:
                    font_size = theme.get("content_font_size", 18)
                    textbox = self._add_textbox(
                        slide,
                        margin, y_position,
                        DEFAULT_SLIDE_WIDTH - 2 * margin, Pt(font_size + 10),
                        theme
                    )
                    
                    paragraph_data = {
                        "text": f"📍 {text}",  # 使用简单图标
                        "font": {
                            "size": font_size,
                            "color": theme.get("primary_color", "#000000").replace("#", "")
                        }
                    }
                    
                    self._add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                    y_position += Pt(font_size + 15)
        
        return y_position + Pt(10)
    
    def _add_chart_from_plate(
        self, 
        slide: Slide, 
        node: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """从PlateNode添加图表"""
        chart_type = node.get('chartType', 'column')
        data = node.get('data', [])
        
        if not data:
            return y_position
        
        try:
            # 创建图表数据
            chart_data = ChartData()
            chart_data.categories = [item.get('label', f'Item {i}') for i, item in enumerate(data)]
            chart_data.add_series('数据', [item.get('value', 0) for item in data])
            
            # 选择图表类型
            if chart_type == 'bar':
                chart_type_enum = XL_CHART_TYPE.BAR_CLUSTERED
            elif chart_type == 'line':
                chart_type_enum = XL_CHART_TYPE.LINE
            elif chart_type == 'pie':
                chart_type_enum = XL_CHART_TYPE.PIE
            else:
                chart_type_enum = XL_CHART_TYPE.COLUMN_CLUSTERED
            
            # 添加图表
            chart_width = DEFAULT_SLIDE_WIDTH - 2 * margin
            chart_height = Pt(300)
            
            chart_shape = slide.shapes.add_chart(
                chart_type_enum,
                margin, y_position,
                chart_width, chart_height,
                chart_data
            )
            
            # 应用图表样式
            chart = chart_shape.chart
            chart.has_legend = True
            chart.legend.position = XL_LEGEND_POSITION.RIGHT
            
            return y_position + chart_height + Pt(20)
            
        except Exception as e:
            self.logger.warning(f"添加图表失败: {e}")
            return y_position
    
    def _add_textbox(
        self, 
        slide: Slide, 
        left: Pt, 
        top: Pt, 
        width: Pt, 
        height: Pt,
        theme: Dict[str, Any]
    ):
        """添加文本框"""
        return slide.shapes.add_textbox(left, top, width, height)
    
    def _add_paragraphs(self, text_frame: TextFrame, paragraph_models: List[Dict[str, Any]], theme: Dict[str, Any]):
        """添加段落"""
        text_frame.clear()
        
        for i, paragraph_model in enumerate(paragraph_models):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            self._populate_paragraph(p, paragraph_model, theme)
    
    def _populate_paragraph(self, paragraph: _Paragraph, paragraph_model: Dict[str, Any], theme: Dict[str, Any]):
        """填充段落"""
        # 设置段落文本
        text = paragraph_model.get("text", "")
        paragraph.text = text
        
        # 应用字体
        font_config = paragraph_model.get("font", {})
        if font_config:
            self._apply_font_to_paragraph(paragraph, font_config)
        
        # 设置对齐方式
        alignment = paragraph_model.get("alignment", "center")
        if alignment == "center":
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.CENTER
        elif alignment == "right":
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.RIGHT
        elif alignment == "left":
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.LEFT
    
    def _apply_font_to_paragraph(self, paragraph: _Paragraph, font_config: Dict[str, Any]):
        """应用字体到段落"""
        try:
            for run in paragraph.runs:
                font = run.font
                font.name = font_config.get("name", "Microsoft YaHei")
                font.size = Pt(font_config.get("size", 16))
                font.bold = font_config.get("bold", False)
                font.italic = font_config.get("italic", False)
                
                color = font_config.get("color", "#000000")
                if color.startswith("#"):
                    color = color[1:]
                font.color.rgb = RGBColor.from_string(color)
        except Exception as e:
            self.logger.warning(f"应用段落字体失败: {e}")
    
    def _extract_text_from_plate_children(self, children: List[Dict[str, Any]]) -> str:
        """从PlateNode children中提取文本"""
        text_parts = []
        
        for child in children:
            if isinstance(child, dict):
                if 'text' in child:
                    text_parts.append(str(child['text']))
                elif 'children' in child:
                    # 递归处理嵌套children
                    nested_text = self._extract_text_from_plate_children(child['children'])
                    if nested_text:
                        text_parts.append(nested_text)
            elif isinstance(child, str):
                text_parts.append(child)
        
        return ' '.join(text_parts).strip()
    
    def _parse_presentation_content(self, content: Any) -> Dict[str, Any]:
        """解析演示文稿内容"""
        if isinstance(content, str):
            try:
                content = json.loads(content)
            except json.JSONDecodeError:
                self.logger.warning("无法解析JSON内容，返回空幻灯片")
                return {"slides": []}
        
        if isinstance(content, dict):
            return content
        
        return {"slides": []}
    
    def _get_theme_config(self, theme_config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """获取主题配置"""
        default_theme = {
            "background_color": "#FFFFFF",
            "primary_color": "#000000", 
            "secondary_color": "#666666",
            "accent_color": "#0066CC",
            "font_family": "Microsoft YaHei",
            "title_font_size": 32,
            "content_font_size": 18
        }
        
        if theme_config:
            # 记录主题配置信息
            theme_name = theme_config.get("theme", "default")
            self.logger.info(
                "处理主题配置",
                extra_data={
                    "theme": theme_name,
                    "image_model": theme_config.get("image_model"),
                    "presentation_style": theme_config.get("presentation_style"),
                    "language": theme_config.get("language", "zh-CN")
                }
            )
            
            # 从主题配置服务获取完整配置
            try:
                from app.services.theme_config_service import theme_config_service
                
                # 获取主题特定配置
                if theme_name and theme_name != "default":
                    theme_specific_config = theme_config_service.convert_theme_for_export(
                        theme_name=theme_name,
                        mode="light"
                    )
                    if theme_specific_config:
                        default_theme.update(theme_specific_config)
                
                # 获取演示风格配置
                presentation_style = theme_config.get("presentation_style")
                if presentation_style:
                    style_config = theme_config_service.convert_theme_for_export(
                        presentation_style=presentation_style
                    )
                    if style_config:
                        default_theme.update(style_config)
                        
            except Exception as e:
                self.logger.warning(f"获取主题配置服务失败: {e}")
            
            # 应用传入的配置覆盖默认值
            for key, value in theme_config.items():
                if value is not None:
                    default_theme[key] = value
        
        return default_theme
    
    def _create_title_slide(self, title: str, theme: Dict[str, Any]):
        """创建标题幻灯片"""
        slide = self._ppt.slides.add_slide(self._ppt.slide_layouts[BLANK_SLIDE_LAYOUT])
        
        # 设置背景
        if self._slide_fill:
            try:
                background = slide.background
                background.fill.solid()
                color = self._slide_fill.get("color", "FFFFFF")
                background.fill.fore_color.rgb = RGBColor.from_string(color)
            except Exception as e:
                self.logger.warning(f"设置标题页背景失败: {e}")
        
        # 添加标题
        title_box = self._add_textbox(
            slide,
            Pt(100), Pt(250), 
            DEFAULT_SLIDE_WIDTH - Pt(200), Pt(100),
            theme
        )
        
        paragraph_data = {
            "text": title,
            "font": {
                "size": theme.get("title_font_size", 32),
                "bold": True,
                "color": theme.get("primary_color", "#000000").replace("#", "")
            },
            "alignment": "center"
        }
        
        self._add_paragraphs(title_box.text_frame, [paragraph_data], theme)
    
    def _resolve_image_path(self, image_url: str) -> Optional[str]:
        """
        解析图片路径，支持本地图片和远程图片
        
        Args:
            image_url: 图片URL，可能是本地API路径或远程URL
            
        Returns:
            str: 实际的本地文件路径，如果无法解析返回None
        """
        try:
            if not image_url:
                return None
            
            # 1. 检查是否是本地API路径（如：/api/v1/images/20240708/generated_xxx.jpg）
            if image_url.startswith('/api/v1/images/'):
                local_path = image_storage_service.get_local_path_by_url(image_url)
                if local_path and local_path.exists():
                    self.logger.debug(f"使用本地存储图片: {local_path}")
                    return str(local_path)
            
            # 2. 检查是否是绝对本地路径
            if os.path.isabs(image_url) and os.path.exists(image_url):
                self.logger.debug(f"使用绝对路径图片: {image_url}")
                return image_url
            
            # 3. 检查是否是相对路径（相对于workspace）
            if not image_url.startswith(('http://', 'https://')):
                workspace_path = Path(settings.workspace_dir) / image_url
                if workspace_path.exists():
                    self.logger.debug(f"使用相对路径图片: {workspace_path}")
                    return str(workspace_path)
            
            # 4. 如果是远程URL，尝试临时下载
            if image_url.startswith(('http://', 'https://')):
                temp_path = self._download_temp_image(image_url)
                if temp_path:
                    self.logger.debug(f"临时下载远程图片: {temp_path}")
                    return temp_path
            
            self.logger.warning(f"无法解析图片路径: {image_url}")
            return None
            
        except Exception as e:
            self.logger.error(f"解析图片路径失败: {e}")
            return None
    
    def _download_temp_image(self, image_url: str) -> Optional[str]:
        """
        临时下载远程图片到本地
        
        Args:
            image_url: 远程图片URL
            
        Returns:
            str: 临时文件路径，失败返回None
        """
        try:
            import httpx
            import tempfile
            from urllib.parse import urlparse
            
            # 解析URL获取文件扩展名
            parsed_url = urlparse(image_url)
            ext = '.jpg'  # 默认扩展名
            if parsed_url.path:
                path_ext = os.path.splitext(parsed_url.path)[1]
                if path_ext.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
                    ext = path_ext.lower()
            
            # 创建临时文件
            temp_dir = Path(settings.workspace_dir) / "temp_images"
            temp_dir.mkdir(parents=True, exist_ok=True)
            
            temp_file = tempfile.NamedTemporaryFile(
                delete=False, 
                suffix=ext, 
                dir=temp_dir
            )
            
            # 下载图片
            with httpx.Client(timeout=30.0) as client:
                response = client.get(image_url)
                response.raise_for_status()
                
                # 检查内容类型
                content_type = response.headers.get('content-type', '')
                if not content_type.startswith('image/'):
                    self.logger.warning(f"不是图片类型: {content_type}")
                    temp_file.close()
                    os.unlink(temp_file.name)
                    return None
                
                # 写入文件
                temp_file.write(response.content)
                temp_file.close()
                
                self.logger.info(f"临时下载图片成功: {temp_file.name}, 大小: {len(response.content)} bytes")
                return temp_file.name
                
        except Exception as e:
            self.logger.error(f"临时下载图片失败: {e}")
            return None
    
    def _sanitize_filename(self, filename: str) -> str:
        """清理文件名，保留扩展名"""
        # 分离文件名和扩展名
        name, ext = os.path.splitext(filename)
        # 清理文件名部分，但保留扩展名中的点号
        name = re.sub(r'[^\w\s-]', '', name)
        name = re.sub(r'[-\s]+', '-', name)
        name = name.strip('-')
        # 重新组合文件名和扩展名
        return name + ext

    # 保留原有的一些兼容方法
    def add_and_populate_slide(self, slide_data: Dict[str, Any], theme: Dict[str, Any]):
        """兼容方法"""
        return self._add_and_populate_slide(slide_data, theme) 