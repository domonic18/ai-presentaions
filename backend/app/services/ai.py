"""
AI服务模块
提供演示文稿内容生成、图像生成等AI功能
"""

import asyncio
import json
import openai
from typing import Dict, Any, List, Optional, AsyncGenerator, Union
from app.core.config import settings
from app.core.mlflow_integration import get_mlflow_tracker
from app.schemas.presentation import GenerationRequest
from app.core.logging import get_logger
from app.prompts import PromptManager, get_prompt_manager

# 获取日志记录器
logger = get_logger(__name__)


class ModelConfig:
    """模型配置类"""
    
    def __init__(self, config_dict: Dict[str, Any]):
        self.name = config_dict.get("name", "")
        self.api_key = config_dict.get("api_key", "")
        self.base_url = config_dict.get("base_url", "https://api.openai.com/v1")
        self.enabled = config_dict.get("enabled", True)
        self.provider = config_dict.get("provider", "openai")
        self.description = config_dict.get("description", "")
    
    def get_client(self) -> openai.AsyncOpenAI:
        """获取异步OpenAI客户端"""
        return openai.AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )


class ContentChunk:
    """内容块类"""
    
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
    """状态更新类"""
    
    def __init__(self, status: str):
        self.status = status
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": "status",
            "status": self.status
        }


class PresentationAIService:
    """演示文稿AI服务"""
    
    def __init__(self):
        """初始化AI服务"""
        self.mlflow_tracker = get_mlflow_tracker()
        self.prompt_manager = get_prompt_manager()
        
        # 初始化MLflow跟踪
        self._initialize_mlflow()
        
        # 获取可用模型配置
        self._load_model_configs()
        
        # 设置默认模型
        self.default_text_model = self._get_default_text_model()
        self.default_image_model = self._get_default_image_model()
        
        # 为了保持向后兼容，保留旧的属性名
        self.text_model_configs = self.text_models
        self.image_model_configs = self.image_models
    
    def _initialize_mlflow(self):
        """初始化MLflow跟踪"""
        try:
            # 初始化MLflow跟踪器
            self.mlflow_tracker.initialize()
            
            # 如果MLflow初始化成功，启用OpenAI自动记录
            if self.mlflow_tracker.is_initialized:
                self.mlflow_tracker.enable_openai_autolog()
                logger.info(
                    message="MLflow跟踪已启用",
                    extra_data={
                        "tracking_uri": settings.mlflow_tracking_uri,
                        "experiment_name": settings.mlflow_experiment_name,
                        "autolog_enabled": self.mlflow_tracker.autolog_enabled
                    },
                    operation="ai_service_mlflow_init"
                )
            else:
                logger.warning(
                    message="MLflow跟踪未能初始化，将在没有跟踪的情况下运行",
                    operation="ai_service_mlflow_init_failed"
                )
        except Exception as e:
            logger.error(
                message="初始化MLflow跟踪时出现错误",
                operation="ai_service_mlflow_init_error",
                exception=e
            )
    
    def _load_model_configs(self):
        """加载模型配置"""
        self.text_models = [
            ModelConfig(config) for config in settings.text_models 
            if config.get("enabled", True)
        ]
        self.image_models = [
            ModelConfig(config) for config in settings.image_models 
            if config.get("enabled", True)
        ]
    
    def _get_default_text_model(self) -> Optional[ModelConfig]:
        """获取默认文本模型"""
        return self.text_models[0] if self.text_models else None
    
    def _get_default_image_model(self) -> Optional[ModelConfig]:
        """获取默认图像模型"""
        return self.image_models[0] if self.image_models else None

    def get_text_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取文本模型"""
        return self._find_model_config(model_name, "text")

    def get_image_model_by_name(self, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取图像模型"""
        return self._find_model_config(model_name, "image")

    def get_available_models(self) -> Dict[str, Any]:
        """获取可用模型列表"""
        # 为了保持向后兼容，保留原有的结构
        return {
            "text_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled
                }
                for model in self.text_models
            ],
            "image_models": [
                {
                    "name": model.name,
                    "provider": model.provider,
                    "description": getattr(model, 'description', ''),
                    "enabled": model.enabled
                }
                for model in self.image_models
            ],
            "embedding_models": [],  # 暂时保留空列表保持兼容性
            "defaults": getattr(settings, 'model_defaults', {})  # 保持向后兼容
        }

    def _find_model_config(self, model_name: str, model_type: str) -> Optional[ModelConfig]:
        """查找指定模型配置"""
        models = self.text_models if model_type == "text" else self.image_models
        for model in models:
            if model.name == model_name:
                return model
        return None

    async def generate_content_stream(
        self,
        request: GenerationRequest,
        presentation_id: str,
        session_token: str,
        ai_model_name: Optional[str] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """流式生成演示文稿内容"""
        logger.ai_operation(
            operation="开始生成演示文稿内容",
            details={
                "presentation_id": presentation_id,
                "session_token": session_token,
                "slide_count": request.slide_count,
                "ai_model_name": ai_model_name
            }
        )
        
        # 获取要使用的模型配置
        text_model = self.get_text_model_by_name(ai_model_name) if ai_model_name else self.default_text_model
        
        if not text_model:
            yield {
                "type": "error",
                "error": "没有可用的文本生成模型配置"
            }
            return
        
        # 确保MLflow已初始化
        if self.mlflow_tracker.is_initialized:
            # 使用MLflow上下文管理器确保OpenAI API调用被正确记录
            import mlflow
            
            run_name = f"presentation_generation_{session_token[:8]}"
            tags = {
                "presentation_id": presentation_id,
                "session_token": session_token,
                "model_name": text_model.name,
                "slide_count": str(request.slide_count)
            }
            
            with mlflow.start_run(run_name=run_name, tags=tags) as mlflow_run:
                # 记录生成参数
                params = {
                    "model_name": text_model.name,
                    "slide_count": request.slide_count,
                    "language": request.language,
                    "theme": request.theme,
                    "temperature": request.generation_options.get('temperature', 0.7) if request.generation_options else 0.7,
                    "include_images": request.generation_options.get('include_images', False) if request.generation_options else False
                }
                mlflow.log_params(params)
                
                # 在MLflow运行上下文中执行生成
                async for result in self._execute_generation_in_context(request, text_model, presentation_id, session_token):
                    yield result
        else:
            # 如果MLflow未初始化，直接执行生成
            async for result in self._execute_generation_in_context(request, text_model, presentation_id, session_token):
                yield result
    
    async def _execute_generation_in_context(
        self,
        request: GenerationRequest,
        text_model: ModelConfig,
        presentation_id: str,
        session_token: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """在正确的上下文中执行生成逻辑"""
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
            
            # 记录成功指标
            if self.mlflow_tracker.is_initialized:
                import mlflow
                metrics = {
                    "generation_success": 1.0,
                    "slides_generated": float(request.slide_count)
                }
                mlflow.log_metrics(metrics)
            
        except Exception as e:
            logger.error(
                message="生成过程中出现错误",
                operation="stream_generation_error",
                exception=e,
                extra_data={
                    "presentation_id": presentation_id,
                    "session_token": session_token
                }
            )
            
            # 记录失败指标
            if self.mlflow_tracker.is_initialized:
                import mlflow
                metrics = {
                    "generation_success": 0.0,
                    "error_occurred": 1.0
                }
                mlflow.log_metrics(metrics)
            
            yield {
                "type": "error",
                "error": "生成过程中出现错误，请重试"
            }
    
    async def _generate_outline(self, request: GenerationRequest, model_config: ModelConfig) -> List[Dict[str, Any]]:
        """生成幻灯片大纲"""
        try:
            # 使用prompt管理器渲染提示词
            system_prompt = self.prompt_manager.render_system_prompt(
                "presentation", "outline_generation",
                slide_count=request.slide_count,
                language=request.language
            )
            
            user_prompt = self.prompt_manager.render_user_prompt(
                "presentation", "outline_generation",
                title=request.title,
                description=request.description,
                input_content=request.input_content[:1000],
                slide_count=request.slide_count,
                language=request.language
            )
            
            # 获取模板配置
            template_config = self.prompt_manager.get_template_config("presentation", "outline_generation")
            temperature = template_config.get('temperature', 0.7)
            
            client = model_config.get_client()
            response = await client.chat.completions.create(
                model=model_config.name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=template_config.get('max_tokens', 1000)
            )
            
            # 解析大纲
            outline_text = response.choices[0].message.content
            outline = self._parse_outline_response(outline_text, request.slide_count)
            
            logger.ai_operation(
                operation="生成大纲成功",
                details={
                    "outline_count": len(outline),
                    "slide_count": request.slide_count
                }
            )
            return outline
            
        except Exception as e:
            logger.error(
                message="生成大纲失败",
                operation="generate_outline_error",
                exception=e
            )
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
        
        try:
            # 使用prompt管理器渲染提示词
            system_prompt = self.prompt_manager.render_system_prompt(
                "presentation", "slide_content",
                language=request.language
            )
            
            user_prompt = self.prompt_manager.render_user_prompt(
                "presentation", "slide_content",
                title=request.title,
                slide_index=slide_index + 1,
                slide_title=slide_outline.get('title', ''),
                slide_points=slide_outline.get('points', []),
                needs_image=slide_outline.get('needs_image', False),
                language=request.language
            )
            
            # 获取模板配置
            template_config = self.prompt_manager.get_template_config("presentation", "slide_content")
            temperature = template_config.get('temperature', 0.7)
            
            client = model_config.get_client()
            response = await client.chat.completions.create(
                model=model_config.name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=template_config.get('max_tokens', 800)
            )
            
            content = response.choices[0].message.content
            return self._parse_slide_content_response(content, slide_outline)
            
        except Exception as e:
            logger.error(
                message=f"生成第 {slide_index + 1} 张幻灯片内容失败",
                operation="generate_slide_content_error",
                exception=e,
                extra_data={"slide_index": slide_index}
            )
            return self._create_default_slide_content(slide_index)
    
    async def _generate_image(self, image_prompt: str, model_config: ModelConfig) -> Optional[str]:
        """生成图片"""
        try:
            # 使用prompt管理器优化图片提示词
            enhanced_prompt = self.prompt_manager.render_user_prompt(
                "image", "image_generation",
                image_prompt=image_prompt,
                theme_prompt="professional business presentation"
            )
            
            # 这里应该调用相应的图像生成API
            # 暂时返回占位图片
            await asyncio.sleep(1)  # 模拟生成时间
            return f"https://via.placeholder.com/800x600/4339e6/ffffff?text=Generated+Image"
            
        except Exception as e:
            logger.error(
                message="生成图片失败",
                operation="generate_image_error",
                exception=e,
                extra_data={"image_prompt": image_prompt}
            )
            return None
    
    def _parse_outline_response(self, outline_text: str, slide_count: int) -> List[Dict[str, Any]]:
        """解析大纲响应"""
        try:
            # 尝试解析JSON响应
            outline_data = json.loads(outline_text)
            if isinstance(outline_data, list):
                return outline_data[:slide_count]
        except json.JSONDecodeError:
            pass
        
        # 如果解析失败，返回默认大纲
        return self._create_default_outline_list(slide_count)
    
    def _parse_slide_content_response(self, content: str, outline: Dict[str, Any]) -> Dict[str, Any]:
        """解析幻灯片内容响应"""
        try:
            # 尝试解析JSON响应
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
        return self._create_default_outline_list(request.slide_count, request.title, request.input_content)
    
    def _create_default_outline_list(self, slide_count: int, title: str = "演示文稿", content: str = "") -> List[Dict[str, Any]]:
        """创建默认大纲列表"""
        outline = []
        
        # 根据内容生成更智能的大纲
        if "AI" in title or "人工智能" in title or "机器学习" in title:
            # AI主题的大纲
            ai_topics = [
                {"title": f"{title}", "points": ["引言", "背景介绍"], "needs_image": True, "slide_type": 1},
                {"title": "技术概述", "points": ["核心概念", "技术原理"], "needs_image": True, "slide_type": 2},
                {"title": "应用场景", "points": ["实际应用", "案例分析"], "needs_image": True, "slide_type": 3},
                {"title": "发展趋势", "points": ["未来展望", "技术挑战"], "needs_image": False, "slide_type": 2},
                {"title": "总结", "points": ["要点回顾", "谢谢聆听"], "needs_image": False, "slide_type": 4}
            ]
            return ai_topics[:slide_count]
        elif "区块链" in title:
            # 区块链主题的大纲
            blockchain_topics = [
                {"title": f"{title}", "points": ["介绍", "概述"], "needs_image": True, "slide_type": 1},
                {"title": "技术原理", "points": ["分布式账本", "密码学哈希", "共识机制"], "needs_image": True, "slide_type": 2},
                {"title": "应用场景", "points": ["数字货币", "供应链管理", "金融服务"], "needs_image": True, "slide_type": 3},
                {"title": "发展趋势", "points": ["技术成熟", "监管政策", "行业应用"], "needs_image": False, "slide_type": 2},
                {"title": "结论", "points": ["总结", "展望"], "needs_image": False, "slide_type": 4}
            ]
            return blockchain_topics[:slide_count]
        else:
            # 通用大纲
            for i in range(slide_count):
                if i == 0:
                    outline.append({
                        "title": title,
                        "points": ["欢迎", "议程概览"],
                        "needs_image": True,
                        "slide_type": 1
                    })
                elif i == slide_count - 1:
                    outline.append({
                        "title": "谢谢观看",
                        "points": ["总结", "问答环节"],
                        "needs_image": False,
                        "slide_type": 4
                    })
                else:
                    outline.append({
                        "title": f"主要内容 {i}",
                        "points": [f"要点 {i}.1", f"要点 {i}.2"],
                        "needs_image": i % 3 == 0,
                        "slide_type": 2
                    })
            return outline
    
    def _create_default_slide_content(self, slide_index: int) -> Dict[str, Any]:
        """创建默认幻灯片内容"""
        return {
            "title": f"幻灯片 {slide_index + 1}",
            "content": "这里是幻灯片的主要内容。",
            "image_prompt": "专业演示图片" if slide_index % 3 == 0 else None
        }

    async def generate_outline_standalone(
        self,
        request: GenerationRequest,
        ai_model_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """独立生成幻灯片大纲（支持MLflow跟踪）"""
        logger.ai_operation(
            operation="开始独立生成大纲",
            details={
                "slide_count": request.slide_count,
                "ai_model_name": ai_model_name,
                "title": request.title
            }
        )
        
        # 获取要使用的模型配置
        text_model = self.get_text_model_by_name(ai_model_name) if ai_model_name else self.default_text_model
        
        if not text_model:
            logger.error(
                message="没有可用的文本生成模型配置",
                operation="outline_generation_no_model"
            )
            return self._create_default_outline(request)
        
        # 如果MLflow已初始化，使用MLflow上下文
        if self.mlflow_tracker.is_initialized:
            import mlflow
            
            run_name = f"outline_generation_{request.title[:20]}"
            tags = {
                "operation": "outline_generation",
                "model_name": text_model.name,
                "slide_count": str(request.slide_count),
                "language": request.language
            }
            
            with mlflow.start_run(run_name=run_name, tags=tags) as mlflow_run:
                # 记录生成参数
                params = {
                    "model_name": text_model.name,
                    "slide_count": request.slide_count,
                    "language": request.language,
                    "title": request.title,
                    "content_length": len(request.input_content) if request.input_content else 0
                }
                mlflow.log_params(params)
                
                # 执行大纲生成
                outline = await self._generate_outline(request, text_model)
                
                # 记录成功指标
                metrics = {
                    "outline_generation_success": 1.0,
                    "outline_items_count": float(len(outline))
                }
                mlflow.log_metrics(metrics)
                
                return outline
        else:
            # 如果MLflow未初始化，直接执行生成
            return await self._generate_outline(request, text_model) 