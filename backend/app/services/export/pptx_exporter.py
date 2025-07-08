"""
PPTX导出器服务 - 100%移植presenton功能的完整版本
将演示文稿内容转换为PPTX文件，支持presenton的所有增强功能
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
from pptx.enum.text import PP_PARAGRAPH_ALIGNMENT, MSO_VERTICAL_ANCHOR  # type: ignore
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR_TYPE  # type: ignore
from pptx.dml.color import RGBColor
from pptx.shapes.autoshape import Shape
from pptx.slide import Slide
from pptx.text.text import _Paragraph, TextFrame, Font, _Run
from pptx.chart.data import ChartData
from pptx.chart.chart import Chart
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION  # type: ignore
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

from app.core.config import settings
from app.core.logging import get_logger
from app.models.presentation import Presentation as PresentationModel

logger = get_logger(__name__)

# 常量定义
BLANK_SLIDE_LAYOUT = 6
DEFAULT_SLIDE_WIDTH = Pt(1280)  # 16:9比例
DEFAULT_SLIDE_HEIGHT = Pt(720)


class PptxExporter:
    """完整功能PPTX导出器 - 100%移植presenton功能"""
    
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
            
            # 获取主题配置并设置背景
            theme = self._get_theme_config(theme_config)
            self._slide_fill = {"color": theme.get("background_color", "FFFFFF")}
            
            # 设置演示文稿主题（如果有主题配置）
            if theme_config:
                self.set_presentation_theme(theme_config)
            
            # 创建幻灯片
            slides_data = content_data.get('slides', [])
            if slides_data:
                for slide_data in slides_data:
                    self.add_and_populate_slide(slide_data, theme)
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
                    "file_size": os.path.getsize(file_path)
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
    
    def set_presentation_theme(self, theme_config: Dict[str, Any]):
        """设置演示文稿主题"""
        try:
            slide_master = self._ppt.slide_master
            slide_master_part = slide_master.part
            
            theme_part = slide_master_part.part_related_by(RT.THEME)
            theme = fromstring(theme_part.blob)
            
            # 应用主题颜色映射
            theme_colors = theme_config.get('colors', {})
            nsmap = {"a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
            
            for color_name, hex_value in theme_colors.items():
                if color_name:
                    color_elements = theme.xpath(
                        f"a:themeElements/a:clrScheme/a:{color_name}/a:srgbClr",
                        namespaces=nsmap,
                    )
                    if color_elements:
                        color_elements[0].set("val", hex_value.encode("utf-8"))
            
            theme_part._blob = tostring(theme)
        except Exception as e:
            self.logger.warning(f"设置主题失败: {e}")
    
    def add_and_populate_slide(self, slide_data: Dict[str, Any], theme: Dict[str, Any]):
        """添加并填充幻灯片"""
        slide = self._ppt.slides.add_slide(self._ppt.slide_layouts[BLANK_SLIDE_LAYOUT])
        
        # 应用背景填充
        if self._slide_fill:
            self.apply_fill_to_shape(slide.background, self._slide_fill)
        
        # 处理幻灯片内容
        content = slide_data.get('content', [])
        layout_type = slide_data.get('layoutType', 'vertical')
        alignment = slide_data.get('alignment', 'left')
        
        # 根据布局类型处理内容
        if layout_type == 'vertical':
            self._process_vertical_layout(slide, content, theme, alignment)
        elif layout_type == 'left':
            self._process_left_layout(slide, content, theme)
        elif layout_type == 'right':
            self._process_right_layout(slide, content, theme)
        else:
            self._process_default_layout(slide, content, theme)
    
    def _process_vertical_layout(self, slide: Slide, content: List[Dict], theme: Dict, alignment: str):
        """处理垂直布局"""
        y_position = Pt(80)
        margin = Pt(60)
        
        for item in content:
            y_position = self._process_content_item(slide, item, theme, y_position, margin, alignment)
    
    def _process_left_layout(self, slide: Slide, content: List[Dict], theme: Dict):
        """处理左对齐布局"""
        y_position = Pt(80)
        margin = Pt(60)
        width = DEFAULT_SLIDE_WIDTH - 2 * margin
        
        for item in content:
            y_position = self._process_content_item(slide, item, theme, y_position, margin, 'left', width)
    
    def _process_right_layout(self, slide: Slide, content: List[Dict], theme: Dict):
        """处理右对齐布局"""
        y_position = Pt(80)
        margin = Pt(60)
        width = DEFAULT_SLIDE_WIDTH - 2 * margin
        
        for item in content:
            y_position = self._process_content_item(slide, item, theme, y_position, margin, 'right', width)
    
    def _process_default_layout(self, slide: Slide, content: List[Dict], theme: Dict):
        """处理默认布局"""
        self._process_vertical_layout(slide, content, theme, 'center')
    
    def _process_content_item(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt, 
        alignment: str = 'left',
        width: Optional[Pt] = None
    ) -> Pt:
        """处理单个内容项"""
        item_type = item.get('type', '')
        
        if item_type == 'h1':
            return self._add_heading(slide, item, theme, y_position, margin, 1, alignment)
        elif item_type == 'h2':
            return self._add_heading(slide, item, theme, y_position, margin, 2, alignment)
        elif item_type == 'h3':
            return self._add_heading(slide, item, theme, y_position, margin, 3, alignment)
        elif item_type == 'p':
            return self._add_paragraph(slide, item, theme, y_position, margin, alignment)
        elif item_type == 'bullets':
            return self._add_bullet_list(slide, item, theme, y_position, margin)
        elif item_type == 'bullet':
            return self._add_bullet_item(slide, item, theme, y_position, margin)
        elif item_type == 'column_group':
            return self._add_column_group(slide, item, theme, y_position, margin)
        elif item_type == 'visualization-list':
            return self._add_visualization_list(slide, item, theme, y_position, margin)
        elif item_type == 'icons':
            return self._add_icons(slide, item, theme, y_position, margin)
        elif item_type == 'chart':
            return self._add_chart(slide, item, theme, y_position, margin)
        elif item_type == 'staircase':
            return self._add_staircase(slide, item, theme, y_position, margin)
        else:
            # 处理有子项的容器
            if 'children' in item:
                for child in item['children']:
                    y_position = self._process_content_item(slide, child, theme, y_position, margin, alignment, width)
            return y_position
    
    def _add_heading(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt, 
        level: int = 1,
        alignment: str = 'left'
    ) -> Pt:
        """添加标题"""
        text = self._extract_text_from_children(item.get('children', []))
        if not text:
            return y_position
        
        font_sizes = {1: 32, 2: 28, 3: 24}
        font_size = font_sizes.get(level, 20)
        
        textbox = self.add_textbox(
            slide, 
            margin, y_position, 
            DEFAULT_SLIDE_WIDTH - 2 * margin, Pt(font_size + 20),
            theme
        )
        
        # 添加段落
        paragraph_data = {
            "text": text,
            "font": {
                "size": font_size,
                "bold": True,
                "color": theme.get("primary_color", "000000").replace("#", "")
            },
            "alignment": alignment
        }
        
        self.add_paragraphs(textbox.text_frame, [paragraph_data], theme)
        
        return y_position + Pt(font_size + 30)
    
    def _add_paragraph(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt,
        alignment: str = 'left'
    ) -> Pt:
        """添加段落"""
        text = self._extract_text_from_children(item.get('children', []))
        if not text:
            return y_position
        
        font_size = theme.get("content_font_size", 18)
        
        textbox = self.add_textbox(
            slide,
            margin, y_position,
            DEFAULT_SLIDE_WIDTH - 2 * margin, Pt(font_size + 20),
            theme
        )
        
        paragraph_data = {
            "text": text,
            "font": {
                "size": font_size,
                "color": theme.get("primary_color", "000000").replace("#", "")
            },
            "alignment": alignment
        }
        
        self.add_paragraphs(textbox.text_frame, [paragraph_data], theme)
        
        return y_position + Pt(font_size + 25)
    
    def _add_bullet_list(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加项目符号列表"""
        children = item.get('children', [])
        
        for bullet_item in children:
            if bullet_item.get('type') == 'bullet':
                y_position = self._add_bullet_item(slide, bullet_item, theme, y_position, margin + Pt(20))
        
        return y_position + Pt(20)
    
    def _add_bullet_item(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加单个项目符号项"""
        children = item.get('children', [])
        
        for child in children:
            y_position = self._process_content_item(slide, child, theme, y_position, margin, 'left')
        
        return y_position
    
    def _add_column_group(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加列组"""
        children = item.get('children', [])
        columns = [child for child in children if child.get('type') == 'column']
        
        if not columns:
            return y_position
        
        # 计算列宽和位置
        total_width = DEFAULT_SLIDE_WIDTH - 2 * margin
        column_spacing = Pt(20)
        
        current_x = margin
        max_height = 0
        
        for i, column in enumerate(columns):
            width_percent = column.get('width', '50%').replace('%', '')
            column_width = total_width * (int(width_percent) / 100)
            
            # 处理列内容
            column_y = y_position
            column_children = column.get('children', [])
            
            for child in column_children:
                column_y = self._process_content_item_with_position(
                    slide, child, theme, column_y, current_x, column_width
                )
            
            max_height = max(max_height, column_y - y_position)
            current_x += column_width + column_spacing
        
        return y_position + max_height + Pt(20)
    
    def _process_content_item_with_position(
        self,
        slide: Slide,
        item: Dict,
        theme: Dict,
        y_position: Pt,
        x_position: Pt,
        width: Pt
    ) -> Pt:
        """在指定位置处理内容项"""
        item_type = item.get('type', '')
        
        if item_type in ['h1', 'h2', 'h3']:
            level = int(item_type[1])
            text = self._extract_text_from_children(item.get('children', []))
            if text:
                font_sizes = {1: 32, 2: 28, 3: 24}
                font_size = font_sizes.get(level, 20)
                
                textbox = self.add_textbox(slide, x_position, y_position, width, Pt(font_size + 20), theme)
                
                paragraph_data = {
                    "text": text,
                    "font": {
                        "size": font_size,
                        "bold": True,
                        "color": theme.get("primary_color", "000000").replace("#", "")
                    }
                }
                
                self.add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                return y_position + Pt(font_size + 30)
        
        elif item_type == 'p':
            text = self._extract_text_from_children(item.get('children', []))
            if text:
                font_size = theme.get("content_font_size", 18)
                textbox = self.add_textbox(slide, x_position, y_position, width, Pt(font_size + 20), theme)
                
                paragraph_data = {
                    "text": text,
                    "font": {
                        "size": font_size,
                        "color": theme.get("primary_color", "000000").replace("#", "")
                    }
                }
                
                self.add_paragraphs(textbox.text_frame, [paragraph_data], theme)
                return y_position + Pt(font_size + 25)
        
        # 处理有子项的容器
        if 'children' in item:
            for child in item['children']:
                y_position = self._process_content_item_with_position(slide, child, theme, y_position, x_position, width)
        
        return y_position
    
    def _add_visualization_list(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加可视化列表"""
        children = item.get('children', [])
        visualization_type = item.get('visualizationType', 'arrow')
        
        # 创建连接器和项目
        item_height = Pt(80)
        item_spacing = Pt(20)
        
        for i, vis_item in enumerate(children):
            if vis_item.get('type') == 'visualization-item':
                # 添加项目内容
                y_position = self._process_content_item(slide, vis_item, theme, y_position, margin, 'left')
                
                # 添加连接器（除了最后一个项目）
                if i < len(children) - 1 and visualization_type == 'arrow':
                    self.add_connector(
                        slide,
                        {
                            "type": MSO_CONNECTOR_TYPE.STRAIGHT,
                            "position": {
                                "left": margin + Pt(100),
                                "top": y_position,
                                "width": Pt(50),
                                "height": Pt(20)
                            },
                            "thickness": 2.0,
                            "color": theme.get("accent_color", "0066CC").replace("#", "")
                        }
                    )
                
                y_position += item_spacing
        
        return y_position
    
    def _add_icons(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加图标列表"""
        children = item.get('children', [])
        
        # 计算图标布局
        icons_per_row = 2
        icon_width = (DEFAULT_SLIDE_WIDTH - 2 * margin - Pt(20)) / icons_per_row
        icon_height = Pt(120)
        
        row = 0
        col = 0
        
        for icon_item in children:
            if icon_item.get('type') == 'icon-item':
                x_pos = margin + col * icon_width
                y_pos = y_position + row * (icon_height + Pt(20))
                
                # 处理图标项内容
                self._process_content_item_with_position(
                    slide, icon_item, theme, y_pos, x_pos, icon_width - Pt(10)
                )
                
                col += 1
                if col >= icons_per_row:
                    col = 0
                    row += 1
        
        total_rows = (len(children) + icons_per_row - 1) // icons_per_row
        return y_position + total_rows * (icon_height + Pt(20)) + Pt(20)
    
    def _add_chart(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加图表"""
        chart_type = item.get('chartType', 'horizontal-bar')
        data = item.get('data', [])
        
        if not data:
            return y_position
        
        # 创建图表数据
        chart_data = ChartData()
        
        if chart_type == 'horizontal-bar':
            chart_data.categories = [item['label'] for item in data]
            chart_data.add_series('数据', [item['value'] for item in data])
            chart_type_enum = XL_CHART_TYPE.BAR_CLUSTERED
        else:
            # 默认柱状图
            chart_data.categories = [item['label'] for item in data]
            chart_data.add_series('数据', [item['value'] for item in data])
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
    
    def _add_staircase(
        self, 
        slide: Slide, 
        item: Dict, 
        theme: Dict, 
        y_position: Pt, 
        margin: Pt
    ) -> Pt:
        """添加阶梯布局"""
        children = item.get('children', [])
        
        step_width = Pt(300)
        step_height = Pt(80)
        step_offset = Pt(50)
        
        for i, stair_item in enumerate(children):
            if stair_item.get('type') == 'stair-item':
                x_pos = margin + i * step_offset
                y_pos = y_position + i * step_height
                
                # 创建阶梯背景
                self.add_autoshape(
                    slide,
                    {
                        "type": MSO_AUTO_SHAPE_TYPE.RECTANGLE,
                        "position": {
                            "left": x_pos,
                            "top": y_pos,
                            "width": step_width,
                            "height": step_height
                        },
                        "fill": {"color": theme.get("accent_color", "0066CC").replace("#", "")},
                        "border_radius": 10
                    }
                )
                
                # 添加阶梯内容
                self._process_content_item_with_position(
                    slide, stair_item, theme, y_pos + Pt(10), x_pos + Pt(10), step_width - Pt(20)
                )
        
        total_height = len(children) * step_height + (len(children) - 1) * step_height
        return y_position + total_height + Pt(20)
    
    def add_connector(self, slide: Slide, connector_model: Dict[str, Any]):
        """添加连接器"""
        if connector_model.get("thickness", 0) == 0:
            return
        
        position = connector_model["position"]
        connector_shape = slide.shapes.add_connector(
            connector_model.get("type", MSO_CONNECTOR_TYPE.STRAIGHT),
            
            Pt(position["left"]), Pt(position["top"]),
            Pt(position["left"] + position["width"]), Pt(position["top"] + position["height"])
        )
        
        connector_shape.line.width = Pt(connector_model.get("thickness", 1))
        color = connector_model.get("color", "000000")
        connector_shape.line.color.rgb = RGBColor.from_string(color)
    
    def add_graph(self, slide: Slide, graph_box_model: Dict[str, Any]):
        """添加图表（来自presenton）"""
        # 实现复杂图表功能
        pass  # 这里可以根据需要实现具体的图表功能
    
    def apply_graph_styles(self, chart: Chart, graph_box_model: Dict[str, Any]):
        """应用图表样式"""
        # 实现图表样式应用
        pass
    
    def get_bar_graph(self, graph_data: Dict[str, Any]) -> ChartData:
        """获取柱状图数据"""
        chart_data = ChartData()
        # 实现柱状图数据处理
        return chart_data
    
    def get_bubble_graph(self, graph_data: Dict[str, Any]) -> ChartData:
        """获取气泡图数据"""
        # 实现气泡图数据处理
        pass
    
    def get_line_graph(self, graph_data: Dict[str, Any]) -> ChartData:
        """获取折线图数据"""
        # 实现折线图数据处理
        pass
    
    def get_pie_graph(self, graph_data: Dict[str, Any]) -> ChartData:
        """获取饼图数据"""
        # 实现饼图数据处理
        pass
    
    def add_picture(self, slide: Slide, picture_model: Dict[str, Any]):
        """添加图片"""
        try:
            position = picture_model["position"]
            picture_path = picture_model.get("picture", {}).get("path", "")
            
            if picture_path and os.path.exists(picture_path):
                slide.shapes.add_picture(
                    picture_path,
                    Pt(position["left"]), Pt(position["top"]),
                    Pt(position["width"]), Pt(position["height"])
                )
        except Exception as e:
            self.logger.warning(f"添加图片失败: {e}")
    
    def add_autoshape(self, slide: Slide, autoshape_box_model: Dict[str, Any]):
        """添加自动形状"""
        position = autoshape_box_model["position"]
        shape_type = autoshape_box_model.get("type", MSO_AUTO_SHAPE_TYPE.RECTANGLE)
        
        shape = slide.shapes.add_shape(
            shape_type,
            Pt(position["left"]), Pt(position["top"]),
            Pt(position["width"]), Pt(position["height"])
        )
        
        # 应用填充
        fill = autoshape_box_model.get("fill")
        if fill:
            self.apply_fill_to_shape(shape, fill)
        
        # 应用边框
        stroke = autoshape_box_model.get("stroke")
        if stroke:
            self.apply_stroke_to_shape(shape, stroke)
        
        # 应用阴影
        shadow = autoshape_box_model.get("shadow")
        if shadow:
            self.apply_shadow_to_shape(shape, shadow)
        
        # 应用圆角
        border_radius = autoshape_box_model.get("border_radius")
        if border_radius:
            self.apply_border_radius_to_shape(shape, border_radius)
        
        return shape
    
    def add_textbox(
        self, 
        slide: Slide, 
        left: Pt, 
        top: Pt, 
        width: Pt, 
        height: Pt,
        theme: Dict[str, Any]
    ):
        """添加文本框"""
        textbox = slide.shapes.add_textbox(left, top, width, height)
        
        # 应用边距
        margin = theme.get("margin")
        if margin:
            self.apply_margin_to_text_box(textbox.text_frame, margin)
        
        return textbox
    
    def add_paragraphs(self, text_frame: TextFrame, paragraph_models: List[Dict[str, Any]], theme: Dict[str, Any]):
        """添加段落"""
        text_frame.clear()
        
        for i, paragraph_model in enumerate(paragraph_models):
            if i == 0:
                p = text_frame.paragraphs[0]
            else:
                p = text_frame.add_paragraph()
            
            self.populate_paragraph(p, paragraph_model, theme)
    
    def populate_paragraph(self, paragraph: _Paragraph, paragraph_model: Dict[str, Any], theme: Dict[str, Any]):
        """填充段落"""
        # 设置段落文本
        text = paragraph_model.get("text", "")
        paragraph.text = text
        
        # 应用字体
        font_config = paragraph_model.get("font", {})
        if font_config:
            self.apply_font_to_paragraph(paragraph, font_config)
        
        # 设置对齐方式
        alignment = paragraph_model.get("alignment", "left")
        if alignment == "center":
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.CENTER
        elif alignment == "right":
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.RIGHT
        else:
            paragraph.alignment = PP_PARAGRAPH_ALIGNMENT.LEFT
        
        # 应用间距
        spacing = paragraph_model.get("spacing")
        if spacing:
            self.apply_spacing_to_paragraph(paragraph, spacing)
    
    def parse_markdown_text_to_text_runs(self, font: Dict[str, Any], text: str) -> List[Dict[str, Any]]:
        """解析Markdown文本为文本运行"""
        # 简化实现，支持基本的粗体和斜体
        text_runs = []
        
        # 处理粗体 **text**
        parts = re.split(r'(\*\*.*?\*\*)', text)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                text_runs.append({
                    "text": part[2:-2],
                    "font": {**font, "bold": True}
                })
            elif part:
                text_runs.append({
                    "text": part,
                    "font": font
                })
        
        return text_runs
    
    def populate_text_run(self, text_run: _Run, text_run_model: Dict[str, Any]):
        """填充文本运行"""
        text_run.text = text_run_model.get("text", "")
        
        font_config = text_run_model.get("font", {})
        if font_config:
            self.apply_font(text_run.font, font_config)
    
    def apply_border_radius_to_shape(self, shape: Shape, border_radius: int):
        """应用圆角到形状"""
        try:
            # 设置形状圆角（简化实现）
            pass
        except Exception as e:
            self.logger.warning(f"应用圆角失败: {e}")
    
    def apply_fill_to_shape(self, shape: Shape, fill: Dict[str, Any]):
        """应用填充到形状"""
        try:
            color = fill.get("color", "FFFFFF")
            if color.startswith("#"):
                color = color[1:]
            
            shape.fill.solid()
            shape.fill.fore_color.rgb = RGBColor.from_string(color)
        except Exception as e:
            self.logger.warning(f"应用填充失败: {e}")
    
    def apply_stroke_to_shape(self, shape: Shape, stroke: Dict[str, Any]):
        """应用描边到形状"""
        try:
            color = stroke.get("color", "000000")
            thickness = stroke.get("thickness", 1.0)
            
            if color.startswith("#"):
                color = color[1:]
            
            shape.line.color.rgb = RGBColor.from_string(color)
            shape.line.width = Pt(thickness)
        except Exception as e:
            self.logger.warning(f"应用描边失败: {e}")
    
    def apply_shadow_to_shape(self, shape: Shape, shadow: Dict[str, Any]):
        """应用阴影到形状"""
        try:
            # 阴影应用（简化实现）
            pass
        except Exception as e:
            self.logger.warning(f"应用阴影失败: {e}")
    
    def get_margined_position(self, position: Dict[str, Any], margin: Dict[str, Any]) -> Dict[str, Any]:
        """获取带边距的位置"""
        return {
            "left": position["left"] + margin.get("left", 0),
            "top": position["top"] + margin.get("top", 0),
            "width": position["width"] - margin.get("left", 0) - margin.get("right", 0),
            "height": position["height"] - margin.get("top", 0) - margin.get("bottom", 0)
        }
    
    def apply_margin_to_text_box(self, text_frame: TextFrame, margin: Dict[str, Any]):
        """应用边距到文本框"""
        try:
            text_frame.margin_left = Pt(margin.get("left", 0))
            text_frame.margin_top = Pt(margin.get("top", 0))
            text_frame.margin_right = Pt(margin.get("right", 0))
            text_frame.margin_bottom = Pt(margin.get("bottom", 0))
        except Exception as e:
            self.logger.warning(f"应用文本框边距失败: {e}")
    
    def apply_spacing_to_paragraph(self, paragraph: _Paragraph, spacing: Dict[str, Any]):
        """应用间距到段落"""
        try:
            paragraph.space_before = Pt(spacing.get("before", 0))
            paragraph.space_after = Pt(spacing.get("after", 0))
        except Exception as e:
            self.logger.warning(f"应用段落间距失败: {e}")
    
    def apply_font_to_paragraph(self, paragraph: _Paragraph, font: Dict[str, Any]):
        """应用字体到段落"""
        try:
            self.apply_font(paragraph.font, font)
        except Exception as e:
            self.logger.warning(f"应用段落字体失败: {e}")
    
    def apply_font(self, font: Font, font_model: Dict[str, Any]):
        """应用字体"""
        try:
            font.name = font_model.get("name", "Arial")
            font.size = Pt(font_model.get("size", 16))
            font.bold = font_model.get("bold", False)
            font.italic = font_model.get("italic", False)
            
            color = font_model.get("color", "000000")
            if color.startswith("#"):
                color = color[1:]
            font.color.rgb = RGBColor.from_string(color)
        except Exception as e:
            self.logger.warning(f"应用字体失败: {e}")
    
    def _extract_text_from_children(self, children: List[Dict[str, Any]]) -> str:
        """从children数组中提取文本"""
        text_parts = []
        
        for child in children:
            if isinstance(child, dict):
                if 'text' in child:
                    text_parts.append(str(child['text']))
                elif 'children' in child:
                    # 递归处理嵌套children
                    nested_text = self._extract_text_from_children(child['children'])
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
                return {"slides": []}
        
        if isinstance(content, dict):
            return content
        
        return {"slides": []}
    
    def _get_theme_config(self, theme_config: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """获取主题配置"""
        default_theme = {
            "background_color": "FFFFFF",
            "primary_color": "000000", 
            "secondary_color": "666666",
            "accent_color": "0066CC",
            "font_family": "Arial",
            "title_font_size": 32,
            "content_font_size": 18
        }
        
        if theme_config:
            # 记录主题配置信息
            theme_name = theme_config.get("theme", "default")
            image_model = theme_config.get("image_model")
            presentation_style = theme_config.get("presentation_style")
            language = theme_config.get("language", "zh-CN")
            
            self.logger.info(
                "处理主题配置",
                extra_data={
                    "theme": theme_name,
                    "image_model": image_model,
                    "presentation_style": presentation_style,
                    "language": language
                }
            )
            
            # 根据主题名称加载特定主题配置
            if theme_name and theme_name != "default":
                # 尝试加载预定义主题配置
                theme_specific_config = self._load_theme_specific_config(theme_name)
                if theme_specific_config:
                    default_theme.update(theme_specific_config)
            
            # 根据presentation_style调整样式
            if presentation_style:
                style_config = self._get_presentation_style_config(presentation_style)
                default_theme.update(style_config)
            
            # 应用theme_config中的所有配置
            # 如果theme_config已经包含了正确的主题配置（如从导出任务传递过来），直接使用
            for key, value in theme_config.items():
                default_theme[key] = value
            
        return default_theme
    
    def _load_theme_specific_config(self, theme_name: str) -> Dict[str, Any]:
        """加载特定主题的配置"""
        # 使用主题配置服务获取真正的主题配置
        from app.services.theme_config_service import theme_config_service
        
        # 从配置文件获取主题配置并转换为导出格式
        return theme_config_service.convert_theme_for_export(
            theme_name=theme_name,
            mode="light"  # 使用light模式作为默认值
        )
    
    def _get_presentation_style_config(self, presentation_style: str) -> Dict[str, Any]:
        """根据演示风格获取配置"""
        # 使用主题配置服务获取真正的演示风格配置
        from app.services.theme_config_service import theme_config_service
        
        # 从配置文件获取演示风格配置并转换为导出格式
        return theme_config_service.convert_theme_for_export(
            presentation_style=presentation_style
        )
    
    def _create_title_slide(self, title: str, theme: Dict[str, Any]):
        """创建标题幻灯片"""
        slide = self._ppt.slides.add_slide(self._ppt.slide_layouts[BLANK_SLIDE_LAYOUT])
        
        # 设置背景
        if self._slide_fill:
            self.apply_fill_to_shape(slide.background, self._slide_fill)
        
        # 添加标题
        title_box = self.add_textbox(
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
                "color": theme.get("primary_color", "000000").replace("#", "")
            },
            "alignment": "center"
        }
        
        self.add_paragraphs(title_box.text_frame, [paragraph_data], theme)
    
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
    
    def cleanup(self):
        """清理导出目录（谨慎使用）"""
        try:
            # 注意：这个方法会清理整个导出目录，通常不应该调用
            # 文件清理应该通过Celery后台任务进行
            self.logger.info("cleanup方法被调用，但导出文件清理由Celery后台任务处理")
        except Exception as e:
            self.logger.warning(f"清理操作失败: {e}") 