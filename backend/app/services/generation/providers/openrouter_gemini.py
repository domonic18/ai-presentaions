"""
OpenRouter Gemini 图片生成适配器
支持通过OpenRouter调用Gemini 2.5模型进行对话式图片生成
"""

import logging
import json
import aiohttp
from typing import Optional, List, Dict, Any
from app.core.base import BaseImageProvider, ImageGenerationResult

logger = logging.getLogger(__name__)


class OpenRouterGeminiImageProvider(BaseImageProvider):
    """OpenRouter Gemini 图片生成适配器 - 对话式图片生成"""
    
    # OpenRouter API配置
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    DEFAULT_TIMEOUT = 120  # 对话式生成可能需要更长时间
    DEFAULT_MAX_RETRIES = 2
    
    # Gemini 2.5 模型配置
    GEMINI_MODEL_NAME = "google/gemini-2.5-flash-image-preview"
    
    def __init__(self, model_config):
        super().__init__(model_config)
        self.session = None
    
    async def _ensure_session(self):
        """确保aiohttp会话存在"""
        if self.session is None:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.DEFAULT_TIMEOUT)
            )
    
    async def generate_image(
        self,
        prompt: str,
        size: Optional[str] = None,
        quality: Optional[str] = None,
        **kwargs
    ) -> ImageGenerationResult:
        """
        通过OpenRouter调用Gemini 2.5进行对话式图片生成
        
        Gemini 2.5 使用对话方式生成图片，不是标准的图片生成API
        """
        try:
            await self._ensure_session()
            
            # 验证配置
            if not hasattr(self.model_config, 'api_key') or not self.model_config.api_key:
                raise ValueError("OpenRouter API密钥未配置")
            
            # 构建对话式请求
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"请根据以下描述生成一张图片：{prompt}"
                        }
                    ]
                }
            ]
            
            # 添加尺寸和质量要求到提示词
            if size:
                messages[0]["content"][0]["text"] += f"，尺寸要求：{size}"
            if quality:
                quality_map = {"hd": "高质量", "standard": "标准质量"}
                quality_text = quality_map.get(quality, quality)
                messages[0]["content"][0]["text"] += f"，{quality_text}"
            
            request_payload = {
                "model": self.GEMINI_MODEL_NAME,
                "messages": messages,
                "max_tokens": 4096
            }
            
            logger.info(
                "调用OpenRouter Gemini图片生成: model=%s, prompt_length=%d",
                self.GEMINI_MODEL_NAME, len(prompt)
            )
            
            # 调用OpenRouter API
            headers = {
                "Authorization": f"Bearer {self.model_config.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://ai-presentation.example.com",
                "X-Title": "AI幻灯片助手"
            }
            
            async with self.session.post(
                f"{self.OPENROUTER_BASE_URL}/chat/completions",
                headers=headers,
                json=request_payload
            ) as response:
                
                if response.status == 200:
                    response_data = await response.json()
                    image_url = self._extract_image_url(response_data)
                    
                    if image_url:
                        logger.info("OpenRouter Gemini图片生成成功")
                        
                        metadata = self._extract_metadata(response_data, {
                            "prompt": prompt,
                            "size": size,
                            "quality": quality
                        })
                        
                        return ImageGenerationResult(
                            success=True,
                            image_url=image_url,
                            metadata=metadata
                        )
                    else:
                        error_msg = "OpenRouter API返回的响应中没有找到图片URL"
                        logger.warning(error_msg)
                        return ImageGenerationResult(
                            success=False,
                            error_message=error_msg
                        )
                else:
                    error_text = await response.text()
                    error_msg = f"OpenRouter API错误: {response.status} - {error_text}"
                    logger.error(error_msg)
                    return ImageGenerationResult(
                        success=False,
                        error_message=error_msg
                    )
                        
        except aiohttp.ClientError as e:
            error_msg = f"OpenRouter网络连接错误: {str(e)}"
            logger.error(error_msg)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )
        except Exception as e:
            error_msg = f"OpenRouter图片生成失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return ImageGenerationResult(
                success=False,
                error_message=error_msg
            )
    
    def _extract_image_url(self, response_data: Dict[str, Any]) -> Optional[str]:
        """从OpenRouter响应中提取图片URL或base64编码的图片数据"""
        try:
            # Gemini 2.5 通常会在响应中返回图片URL或base64编码的图片数据
            if response_data.get("choices") and len(response_data["choices"]) > 0:
                choice = response_data["choices"][0]
                message = choice.get("message", {})
                
                # 检查是否有图片内容 - 优先检查message中的images字段
                if message.get("images") and isinstance(message["images"], list):
                    for image_item in message["images"]:
                        if isinstance(image_item, dict):
                            # 检查是否有image_url字段包含base64数据
                            image_url_data = image_item.get("image_url")
                            if image_url_data:
                                # 如果image_url是字典，检查其中的url字段
                                if isinstance(image_url_data, dict):
                                    url_value = image_url_data.get("url")
                                    if url_value and isinstance(url_value, str):
                                        # 检查是否是base64编码的数据 (data:image/格式)
                                        if url_value.startswith("data:image/"):
                                            return url_value
                                        # 或者是普通的URL
                                        elif url_value.startswith("http"):
                                            return url_value
                                # 如果image_url直接是字符串
                                elif isinstance(image_url_data, str):
                                    # 检查是否是base64编码的数据 (data:image/格式)
                                    if image_url_data.startswith("data:image/"):
                                        return image_url_data
                                    # 或者是普通的URL
                                    elif image_url_data.startswith("http"):
                                        return image_url_data
                
                # 检查是否有图片内容
                if message.get("content"):
                    content = message["content"]
                    
                    # 如果是字符串，尝试解析JSON或查找URL/base64
                    if isinstance(content, str):
                        # 尝试解析为JSON
                        try:
                            content_data = json.loads(content)
                            if isinstance(content_data, dict):
                                # 检查是否有image_url字段
                                image_url = content_data.get("image_url")
                                if image_url:
                                    # 检查是否是base64编码的数据
                                    if image_url.startswith("data:image/"):
                                        return image_url
                                    # 或者是普通的URL
                                    elif image_url.startswith("http"):
                                        return image_url
                        except json.JSONDecodeError:
                            # 如果不是JSON，在文本中查找URL或base64数据
                            import re
                            # 查找base64编码的图片数据
                            base64_pattern = r'data:image\/[^;]+;base64,[^\s\"]+'
                            base64_matches = re.findall(base64_pattern, content)
                            if base64_matches:
                                return base64_matches[0]
                            
                            # 查找普通URL
                            url_pattern = r'https?:\/\/[^\s\"]+'
                            urls = re.findall(url_pattern, content)
                            if urls:
                                return urls[0]
                    
                    # 如果是列表，查找图片URL或base64数据
                    elif isinstance(content, list):
                        for item in content:
                            if isinstance(item, dict):
                                # 检查image_url字段
                                image_url = item.get("image_url")
                                if image_url:
                                    # 检查是否是base64编码的数据
                                    if image_url.startswith("data:image/"):
                                        return image_url
                                    # 或者是普通的URL
                                    elif image_url.startswith("http"):
                                        return image_url
                                
                                # 检查url字段
                                url = item.get("url")
                                if url:
                                    # 检查是否是base64编码的数据
                                    if url.startswith("data:image/"):
                                        return url
                                    # 或者是普通的URL
                                    elif url.startswith("http"):
                                        return url
            
            return None
            
        except Exception as e:
            logger.warning("提取图片URL失败: %s", str(e))
            return None
    
    def _extract_metadata(self, response_data: Dict[str, Any], api_params: Dict[str, Any]) -> Dict[str, Any]:
        """提取OpenRouter响应元数据"""
        metadata = {
            'provider': 'openrouter',
            'model': self.GEMINI_MODEL_NAME,
            'prompt': api_params.get('prompt'),
            'size': api_params.get('size'),
            'quality': api_params.get('quality')
        }
        
        # 添加OpenRouter特定的元数据
        if response_data.get("id"):
            metadata['request_id'] = response_data["id"]
        if response_data.get("created"):
            metadata['created'] = response_data["created"]
        if response_data.get("usage"):
            metadata['usage'] = response_data["usage"]
            
        return metadata
    
    def supports_model(self, model_name: str) -> bool:
        """检查是否支持Gemini 2.5模型"""
        return model_name.lower() in [
            self.GEMINI_MODEL_NAME.lower(),
            "gemini-2.5-flash-image-preview",
            "gemini-2.5",
            "google/gemini-2.5"
        ]
    
    def get_supported_models(self) -> List[str]:
        """获取支持的模型列表"""
        return [
            self.GEMINI_MODEL_NAME,
            "gemini-2.5-flash-image-preview",
            "gemini-2.5"
        ]
    
    async def close(self):
        """关闭会话"""
        if self.session:
            await self.session.close()
            self.session = None
    
    def __del__(self):
        """析构函数，确保会话关闭"""
        import asyncio
        if self.session:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    loop.create_task(self.close())
                else:
                    asyncio.run(self.close())
            except:
                pass