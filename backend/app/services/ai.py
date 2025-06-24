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
            "embedding_models": [],
            "defaults": getattr(settings, 'model_defaults', {})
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
            error_msg = "没有可用的文本生成模型配置"
            logger.error(
                message=error_msg,
                operation="stream_generation_no_model"
            )
            yield {
                "type": "error",
                "error": error_msg
            }
            return
        
        # 记录MLflow参数（如果已启用autolog，这些会自动记录）
        if self.mlflow_tracker.is_initialized:
            import mlflow
            try:
                mlflow.log_params({
                    "model_name": text_model.name,
                    "slide_count": request.slide_count,
                    "language": request.language,
                    "presentation_id": presentation_id
                })
            except Exception as e:
                logger.warning(
                    message="记录MLflow参数失败",
                    extra_data={"error": str(e)},
                    operation="mlflow_log_params_warning"
                )
        
        # 在正确的上下文中执行生成
        async for chunk in self._execute_generation_in_context(
            request, text_model, presentation_id, session_token
        ):
            yield chunk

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
                try:
                    mlflow.log_metrics({
                        "generation_success": 1.0,
                        "slides_generated": float(request.slide_count)
                    })
                except Exception as e:
                    logger.warning(
                        message="记录MLflow指标失败",
                        extra_data={"error": str(e)},
                        operation="mlflow_log_metrics_warning"
                    )
            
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
                try:
                    mlflow.log_metrics({
                        "generation_success": 0.0,
                        "error_occurred": 1.0
                    })
                except Exception as e:
                    logger.warning(
                        message="记录MLflow失败指标时出错",
                        extra_data={"error": str(e)},
                        operation="mlflow_log_metrics_error"
                    )
            
            yield {
                "type": "error",
                "error": "生成过程中出现错误，请重试"
            }
    
    async def _generate_outline(self, request: GenerationRequest, model_config: ModelConfig) -> List[Dict[str, Any]]:
        """生成幻灯片大纲"""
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
    
    async def _generate_slide_content(
        self,
        request: GenerationRequest,
        outline: List[Dict[str, Any]],
        slide_index: int,
        model_config: ModelConfig
    ) -> Dict[str, Any]:
        """生成单张幻灯片内容"""
        if slide_index >= len(outline):
            raise ValueError(f"幻灯片索引 {slide_index} 超出大纲范围")
        
        slide_outline = outline[slide_index]
        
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
    
    async def _generate_image(self, image_prompt: str, model_config: ModelConfig) -> Optional[str]:
        """生成图片"""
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
    
    def _parse_outline_response(self, outline_text: str, slide_count: int) -> List[Dict[str, Any]]:
        """解析大纲响应"""
        try:
            # 清理响应文本，移除markdown代码块标记
            cleaned_text = outline_text.strip()
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:]
            if cleaned_text.endswith("```"):
                cleaned_text = cleaned_text[:-3]
            cleaned_text = cleaned_text.strip()
            
            # 尝试修复常见的JSON格式问题
            # 如果JSON字符串被截断，尝试闭合它
            if cleaned_text.count('{') > cleaned_text.count('}'):
                missing_braces = cleaned_text.count('{') - cleaned_text.count('}')
                cleaned_text += '}' * missing_braces
            
            if cleaned_text.count('[') > cleaned_text.count(']'):
                missing_brackets = cleaned_text.count('[') - cleaned_text.count(']')
                cleaned_text += ']' * missing_brackets
            
            # 尝试解析JSON响应
            outline_data = json.loads(cleaned_text)
            
            # 处理不同的响应格式
            if isinstance(outline_data, list):
                # 直接是数组格式
                return outline_data[:slide_count]
            elif isinstance(outline_data, dict):
                # 包装在对象中的格式
                if "slides" in outline_data:
                    slides = outline_data["slides"]
                    if isinstance(slides, list):
                        return slides[:slide_count]
                elif "outline" in outline_data:
                    outline = outline_data["outline"]
                    if isinstance(outline, list):
                        return outline[:slide_count]
                else:
                    # 如果是单个对象，包装成数组
                    return [outline_data]
                    
        except json.JSONDecodeError as e:
            logger.error(
                message="大纲JSON解析失败",
                extra_data={
                    "error": str(e), 
                    "text_preview": outline_text[:300],
                    "text_length": len(outline_text)
                },
                operation="outline_parse_error"
            )
            raise ValueError(f"AI响应JSON格式错误: {str(e)}")
        
        # 如果响应格式不符合预期，抛出异常
        raise ValueError(f"AI响应格式不正确，无法识别有效的大纲结构")
    
    def _parse_slide_content_response(self, content: str, outline: Dict[str, Any]) -> Dict[str, Any]:
        """解析幻灯片内容响应"""
        try:
            # 尝试解析JSON响应
            return json.loads(content)
        except json.JSONDecodeError:
            # 解析失败时抛出异常，不返回默认内容
            raise ValueError(f"无法解析幻灯片内容响应: {content[:100]}...")

    async def generate_outline_standalone(
        self,
        request: GenerationRequest,
        ai_model_name: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """独立生成幻灯片大纲"""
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
            raise ValueError("没有可用的文本生成模型配置")
        
        # 直接调用生成方法，MLflow autolog会自动处理跟踪
        return await self._generate_outline(request, text_model) 