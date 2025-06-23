"""
AI服务模块
负责与大模型交互，实现内容生成功能
"""

import asyncio
import json
import time
from typing import Dict, Any, AsyncGenerator, List, Optional
from uuid import uuid4

import openai
from jinja2 import Template
import yaml

from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.presentation import GenerationRequest

logger = get_logger(__name__)


class ModelConfig:
    """模型配置类"""
    def __init__(self, config_dict: Dict[str, Any]):
        self.name = config_dict.get("name", "")
        self.api_key = config_dict.get("api_key", "")
        self.base_url = config_dict.get("base_url", "https://api.openai.com/v1")
        self.provider = config_dict.get("provider", "openai")
        self.description = config_dict.get("description", "")
        self.enabled = config_dict.get("enabled", True)
    
    def get_client(self) -> openai.AsyncOpenAI:
        """获取配置好的OpenAI客户端"""
        return openai.AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )


class ContentChunk:
    """内容块数据结构"""
    def __init__(
        self,
        type: str,
        chunk: str,
        slide_index: int = 0,
        element_type: str = "content"
    ):
        self.type = type
        self.chunk = chunk
        self.slide_index = slide_index
        self.element_type = element_type
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type,
            "chunk": self.chunk,
            "slide_index": self.slide_index,
            "element_type": self.element_type
        }


class StatusUpdate:
    """状态更新数据结构"""
    def __init__(self, status: str):
        self.status = status
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "status",
            "status": self.status
        }


class PresentationAIService:
    """幻灯片AI生成服务"""
    
    def __init__(self):
        # 初始化时不创建客户端，根据具体模型动态创建
        self.text_model_configs = [ModelConfig(config) for config in settings.text_models]
        self.image_model_configs = [ModelConfig(config) for config in settings.image_models]
        
        # 设置默认模型配置
        self.default_text_model = self.text_model_configs[0] if self.text_model_configs else None
        self.default_image_model = self.image_model_configs[0] if self.image_model_configs else None
    
    def get_text_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取文本模型配置"""
        for config in self.text_model_configs:
            if config.name == model_name:
                return config
        return self.default_text_model
    
    def get_image_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取图像模型配置"""
        for config in self.image_model_configs:
            if config.name == model_name:
                return config
        return self.default_image_model
    
    def get_available_models(self) -> Dict[str, Any]:
        """获取可用的AI模型列表"""
        # 从settings中获取启用的模型
        enabled_text_models = [
            {
                "name": model.get("name"),
                "provider": model.get("provider"),
                "description": model.get("description", ""),
                "enabled": model.get("enabled", True)
            }
            for model in settings.text_models
            if model.get("enabled", True)
        ]
        
        enabled_image_models = [
            {
                "name": model.get("name"),
                "provider": model.get("provider"),
                "description": model.get("description", ""),
                "enabled": model.get("enabled", True)
            }
            for model in settings.image_models
            if model.get("enabled", True)
        ]
        
        enabled_embedding_models = [
            {
                "name": model.get("name"),
                "provider": model.get("provider"),
                "description": model.get("description", ""),
                "enabled": model.get("enabled", True)
            }
            for model in settings.embedding_models
            if model.get("enabled", True)
        ]
        
        return {
            "text_models": enabled_text_models,
            "image_models": enabled_image_models,
            "embedding_models": enabled_embedding_models,
            "defaults": settings.model_defaults
        }
    
    def _find_model_config(self, model_name: str, model_type: str) -> Optional[ModelConfig]:
        """查找指定名称和类型的模型配置"""
        if model_type == "text":
            configs = self.text_model_configs
        elif model_type == "image":
            configs = self.image_model_configs
        else:
            return None
        
        for config in configs:
            if config.name == model_name:
                return config
        return None
    
    async def generate_content_stream(
        self,
        request: GenerationRequest,
        presentation_id: str,
        session_token: str,
        ai_model_name: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式生成幻灯片内容"""
        
        logger.info(f"开始生成演示文稿，ID: {presentation_id}, Session: {session_token}")
        
        # 获取要使用的模型配置
        text_model = self.get_text_model_by_name(ai_model_name) if ai_model_name else self.default_text_model
        
        if not text_model:
            yield {
                "type": "error",
                "error": "没有可用的文本生成模型配置"
            }
            return
        
        try:
            # 阶段1: 分析输入内容
            yield StatusUpdate("正在分析输入内容...").to_dict()
            await asyncio.sleep(0.5)
            
            # 阶段2: 生成大纲
            yield StatusUpdate("正在生成幻灯片大纲...").to_dict()
            outline = await self._generate_outline(request, text_model)
            await asyncio.sleep(0.5)
            
            # 阶段3: 逐页生成内容
            for i in range(request.slide_count):
                yield StatusUpdate(f"正在生成第 {i + 1} 张幻灯片...").to_dict()
                
                # 生成幻灯片内容
                slide_content = await self._generate_slide_content(
                    request, outline, i, text_model
                )
                
                # 流式输出标题
                if slide_content.get("title"):
                    title_words = slide_content["title"].split()
                    for word in title_words:
                        yield ContentChunk(
                            type="chunk",
                            chunk=word + " ",
                            slide_index=i,
                            element_type="title"
                        ).to_dict()
                        await asyncio.sleep(0.1)
                
                # 流式输出内容
                if slide_content.get("content"):
                    content_parts = slide_content["content"].split("。")
                    for part in content_parts:
                        if part.strip():
                            yield ContentChunk(
                                type="chunk",
                                chunk=part + "。",
                                slide_index=i,
                                element_type="content"
                            ).to_dict()
                            await asyncio.sleep(0.2)
                
                # 如果需要生成图片
                if request.generation_options.include_images and slide_content.get("image_prompt"):
                    yield StatusUpdate(f"正在为第 {i + 1} 张幻灯片生成配图...").to_dict()
                    image_model = self.default_image_model
                    if image_model:
                        image_url = await self._generate_image(slide_content["image_prompt"], image_model)
                        if image_url:
                            yield ContentChunk(
                                type="chunk",
                                chunk=image_url,
                                slide_index=i,
                                element_type="image"
                            ).to_dict()
                
                await asyncio.sleep(0.3)
            
            # 生成完成
            yield StatusUpdate("生成完成").to_dict()
            yield {
                "type": "complete",
                "presentation": {
                    "id": presentation_id
                }
            }
            
        except Exception as e:
            logger.error(f"生成过程中出现错误: {str(e)}")
            yield {
                "type": "error",
                "error": "生成过程中出现错误，请重试"
            }
    
    async def _generate_outline(self, request: GenerationRequest, model_config: ModelConfig) -> List[Dict[str, Any]]:
        """生成幻灯片大纲"""
        outline_prompt = self._build_outline_prompt(request)
        
        try:
            client = model_config.get_client()
            response = await client.chat.completions.create(
                model=model_config.name,
                messages=[
                    {"role": "system", "content": "你是一个专业的演示文稿大纲生成专家。"},
                    {"role": "user", "content": outline_prompt}
                ],
                temperature=request.generation_options.temperature
            )
            
            # 解析大纲
            outline_text = response.choices[0].message.content
            outline = self._parse_outline(outline_text, request.slide_count)
            
            logger.info(f"生成大纲成功，共 {len(outline)} 张幻灯片")
            return outline
            
        except Exception as e:
            logger.error(f"生成大纲失败: {str(e)}")
            # 返回默认大纲
            return self._create_default_outline(request)
    
    async def _generate_slide_content(
        self,
        request: GenerationRequest,
        outline: List[Dict[str, Any]],
        slide_index: int,
        model_config: ModelConfig
    ) -> Dict[str, Any]:
        """生成单张幻灯片内容"""
        if slide_index >= len(outline):
            return self._create_default_slide_content(slide_index)
        
        slide_outline = outline[slide_index]
        content_prompt = self._build_content_prompt(request, slide_outline, slide_index)
        
        try:
            client = model_config.get_client()
            response = await client.chat.completions.create(
                model=model_config.name,
                messages=[
                    {"role": "system", "content": "你是一个专业的幻灯片内容生成专家。"},
                    {"role": "user", "content": content_prompt}
                ],
                temperature=request.generation_options.temperature
            )
            
            content = response.choices[0].message.content
            return self._parse_slide_content(content, slide_outline)
            
        except Exception as e:
            logger.error(f"生成第 {slide_index + 1} 张幻灯片内容失败: {str(e)}")
            return self._create_default_slide_content(slide_index)
    
    async def _generate_image(self, image_prompt: str, model_config: ModelConfig) -> Optional[str]:
        """生成图片"""
        try:
            client = model_config.get_client()
            # 使用配置的图像模型生成图片
            # 这里应该调用相应的图像生成API
            # 暂时返回占位图片
            await asyncio.sleep(1)  # 模拟生成时间
            return f"https://via.placeholder.com/800x600/4339e6/ffffff?text=Generated+Image"
            
        except Exception as e:
            logger.error(f"生成图片失败: {str(e)}")
            return None
    
    def _build_outline_prompt(self, request: GenerationRequest) -> str:
        """构建大纲生成提示词"""
        return f"""
请为以下主题生成一个包含 {request.slide_count} 张幻灯片的演示文稿大纲：

标题: {request.title}
描述: {request.description}
内容: {request.input_content[:1000]}...
语言: {request.language}

请返回一个结构化的大纲，每张幻灯片包含：
1. 标题
2. 主要内容点
3. 是否需要图片

格式要求：
- 第1张: 标题页
- 第2-{request.slide_count-1}张: 内容页
- 第{request.slide_count}张: 结束页

请用简洁明了的语言，确保逻辑清晰。
"""
    
    def _build_content_prompt(
        self, 
        request: GenerationRequest, 
        slide_outline: Dict[str, Any], 
        slide_index: int
    ) -> str:
        """构建内容生成提示词"""
        return f"""
请为第 {slide_index + 1} 张幻灯片生成详细内容：

幻灯片标题: {slide_outline.get('title', '')}
主要内容点: {slide_outline.get('points', [])}
需要图片: {slide_outline.get('needs_image', False)}

整体主题: {request.title}
语言: {request.language}

要求：
1. 标题简洁有力
2. 内容清晰易懂，不超过200字
3. 如果需要图片，请提供图片描述提示词
4. 适合 {request.language} 语言表达习惯

请返回JSON格式：
{{
    "title": "幻灯片标题",
    "content": "幻灯片内容",
    "image_prompt": "图片描述（如果需要）"
}}
"""
    
    def _parse_outline(self, outline_text: str, slide_count: int) -> List[Dict[str, Any]]:
        """解析大纲文本"""
        # 简单解析，实际项目中可以使用更复杂的解析逻辑
        outline = []
        for i in range(slide_count):
            if i == 0:
                outline.append({
                    "title": "标题页",
                    "points": ["项目介绍", "主要内容"],
                    "needs_image": True
                })
            elif i == slide_count - 1:
                outline.append({
                    "title": "谢谢观看",
                    "points": ["总结", "问答"],
                    "needs_image": False
                })
            else:
                outline.append({
                    "title": f"内容 {i}",
                    "points": ["要点1", "要点2", "要点3"],
                    "needs_image": i % 2 == 0
                })
        return outline
    
    def _parse_slide_content(self, content: str, outline: Dict[str, Any]) -> Dict[str, Any]:
        """解析幻灯片内容"""
        try:
            # 尝试解析JSON
            return json.loads(content)
        except json.JSONDecodeError:
            # 如果解析失败，返回默认内容
            return {
                "title": outline.get("title", "幻灯片标题"),
                "content": content[:200],
                "image_prompt": "专业演示图片" if outline.get("needs_image") else None
            }
    
    def _create_default_outline(self, request: GenerationRequest) -> List[Dict[str, Any]]:
        """创建默认大纲"""
        outline = []
        for i in range(request.slide_count):
            if i == 0:
                outline.append({
                    "title": request.title,
                    "points": ["演示开始"],
                    "needs_image": True
                })
            else:
                outline.append({
                    "title": f"内容 {i}",
                    "points": ["主要内容"],
                    "needs_image": i % 3 == 0
                })
        return outline
    
    def _create_default_slide_content(self, slide_index: int) -> Dict[str, Any]:
        """创建默认幻灯片内容"""
        return {
            "title": f"幻灯片 {slide_index + 1}",
            "content": "这里是幻灯片的主要内容。",
            "image_prompt": "专业演示图片" if slide_index % 3 == 0 else None
        } 