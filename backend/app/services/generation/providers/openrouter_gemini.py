"""
OpenRouter Gemini 图片生成适配器
支持通过OpenRouter调用Gemini模型进行对话式图片生成
"""

import logging
import json
import re
import aiohttp
from typing import Optional, List, Dict, Any
from app.core.base import BaseImageProvider, ImageGenerationResult

logger = logging.getLogger(__name__)


class OpenRouterGeminiImageProvider(BaseImageProvider):
    """OpenRouter Gemini 图片生成适配器 - 对话式图片生成"""
    
    # API配置常量
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    DEFAULT_TIMEOUT = 120
    DEFAULT_MAX_RETRIES = 2
    DEFAULT_MAX_TOKENS = 4096
    
    # HTTP头信息
    HTTP_HEADERS = {
        "Content-Type": "application/json",
    }
    
    # 质量映射
    QUALITY_MAP = {
        "hd": "高质量",
        "standard": "标准质量"
    }
    
    # 支持的模型列表
    SUPPORTED_MODELS = [
        "google/gemini-2.5-flash-image-preview",
        "gemini-2.5-flash-image-preview",
        "gemini-2.5",
        "google/gemini-2.5"
    ]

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
        """通过OpenRouter调用Gemini进行对话式图片生成"""
        try:
            await self._ensure_session()
            
            self._validate_config()
            
            messages = self._build_messages(prompt, size, quality)
            request_payload = self._build_request_payload(messages)
            
            logger.info(
                "调用OpenRouter Gemini图片生成: model=%s, prompt_length=%d",
                self.model_config.name, len(prompt)
            )
            
            response_data = await self._call_openrouter_api(request_payload)
            
            if response_data:
                return self._handle_success_response(response_data, prompt, size, quality)
            else:
                return self._create_error_result("OpenRouter API调用失败")
                
        except aiohttp.ClientError as e:
            error_msg = f"OpenRouter网络连接错误: {str(e)}"
            logger.error(error_msg)
            return self._create_error_result(error_msg)
        except Exception as e:
            error_msg = f"OpenRouter图片生成失败: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return self._create_error_result(error_msg)
    
    def _validate_config(self):
        """验证配置"""
        if not hasattr(self.model_config, 'api_key') or not self.model_config.api_key:
            raise ValueError("OpenRouter API密钥未配置")
    
    def _build_messages(self, prompt: str, size: Optional[str], quality: Optional[str]) -> List[Dict]:
        """构建对话消息"""
        text_content = f"请根据以下描述生成一张图片：{prompt}"
        
        if size:
            text_content += f"，尺寸要求：{size}"
        if quality:
            quality_text = self.QUALITY_MAP.get(quality, quality)
            text_content += f"，{quality_text}"
        
        return [
            {
                "role": "user",
                "content": [{"type": "text", "text": text_content}]
            }
        ]
    
    def _build_request_payload(self, messages: List[Dict]) -> Dict:
        """构建API请求负载"""
        return {
            "model": self.model_config.name,
            "messages": messages,
            "max_tokens": self.DEFAULT_MAX_TOKENS
        }
    
    async def _call_openrouter_api(self, request_payload: Dict) -> Optional[Dict]:
        """调用OpenRouter API"""
        headers = self._build_headers()
        
        async with self.session.post(
            f"{self.OPENROUTER_BASE_URL}/chat/completions",
            headers=headers,
            json=request_payload
        ) as response:
            
            if response.status == 200:
                response_data = await response.json()
                logger.info("OpenRouter API响应结构: choices=%s, message_keys=%s", 
                          len(response_data.get("choices", [])),
                          list(response_data.get("choices", [{}])[0].get("message", {}).keys()) if response_data.get("choices") else [])
                return response_data
            else:
                error_text = await response.text()
                logger.error("OpenRouter API错误: %d - %s", response.status, error_text)
                return None
    
    def _build_headers(self) -> Dict:
        """构建HTTP头信息"""
        headers = self.HTTP_HEADERS.copy()
        headers["Authorization"] = f"Bearer {self.model_config.api_key}"
        return headers
    
    def _handle_success_response(self, response_data: Dict, prompt: str, size: str, quality: str) -> ImageGenerationResult:
        """处理成功响应"""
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
            return self._create_error_result(error_msg)
    
    def _create_error_result(self, error_message: str) -> ImageGenerationResult:
        """创建错误结果"""
        return ImageGenerationResult(
            success=False,
            error_message=error_message
        )
    
    def _extract_image_url(self, response_data: Dict[str, Any]) -> Optional[str]:
        """从OpenRouter响应中提取图片URL或base64编码的图片数据"""
        try:
            if not (response_data.get("choices") and len(response_data["choices"]) > 0):
                logger.debug("响应中没有choices字段或choices为空")
                return None
                
            choice = response_data["choices"][0]
            message = choice.get("message", {})
            
            logger.info("解析message字段内容: %s", json.dumps(message, ensure_ascii=False)[:500])
            
            # 优先检查images字段
            image_url = self._extract_from_images_field(message)
            if image_url:
                logger.debug("从images字段找到图片URL: %s", image_url[:100])
                return image_url
            
            # 检查content字段
            image_url = self._extract_from_content_field(message)
            if image_url:
                logger.debug("从content字段找到图片URL: %s", image_url[:100])
                return image_url
            
            logger.debug("未在响应中找到图片URL")
            return None
            
        except Exception as e:
            logger.warning("提取图片URL失败: %s", str(e))
            return None
    
    def _extract_from_images_field(self, message: Dict) -> Optional[str]:
        """从images字段提取图片URL"""
        if not (message.get("images") and isinstance(message["images"], list)):
            return None
        
        for image_item in message["images"]:
            if not isinstance(image_item, dict):
                continue
                
            image_url_data = image_item.get("image_url")
            if not image_url_data:
                continue
                
            return self._process_image_url_data(image_url_data)
        
        return None
    
    def _extract_from_content_field(self, message: Dict) -> Optional[str]:
        """从content字段提取图片URL"""
        content = message.get("content")
        if not content:
            return None
        
        if isinstance(content, str):
            return self._extract_from_string_content(content)
        elif isinstance(content, list):
            return self._extract_from_list_content(content)
        
        return None
    
    def _extract_from_string_content(self, content: str) -> Optional[str]:
        """从字符串内容中提取图片URL"""
        # 尝试解析为JSON
        try:
            content_data = json.loads(content)
            if isinstance(content_data, dict):
                image_url = content_data.get("image_url")
                if image_url:
                    return self._process_image_url_data(image_url)
        except json.JSONDecodeError:
            pass
        
        # 查找base64编码的图片数据
        base64_matches = re.findall(r'data:image\/[^;]+;base64,[^\s\"]+', content)
        if base64_matches:
            return base64_matches[0]
        
        # 查找普通URL
        urls = re.findall(r'https?:\/\/[^\s\"]+', content)
        if urls:
            return urls[0]
        
        return None
    
    def _extract_from_list_content(self, content: List) -> Optional[str]:
        """从列表内容中提取图片URL"""
        for item in content:
            if not isinstance(item, dict):
                continue
                
            # 检查image_url字段
            image_url = item.get("image_url")
            if image_url:
                result = self._process_image_url_data(image_url)
                if result:
                    return result
            
            # 检查url字段
            url = item.get("url")
            if url and isinstance(url, str):
                result = self._process_image_url_data(url)
                if result:
                    return result
        
        return None
    
    def _process_image_url_data(self, image_url_data: Any) -> Optional[str]:
        """处理图片URL数据"""
        if isinstance(image_url_data, dict):
            url_value = image_url_data.get("url")
            if url_value and isinstance(url_value, str):
                return self._validate_and_return_url(url_value)
        elif isinstance(image_url_data, str):
            return self._validate_and_return_url(image_url_data)
        
        return None
    
    def _validate_and_return_url(self, url: str) -> Optional[str]:
        """验证并返回有效的URL"""
        if url.startswith("data:image/") or url.startswith("http"):
            return url
        return None
    
    def _extract_metadata(self, response_data: Dict[str, Any], api_params: Dict[str, Any]) -> Dict[str, Any]:
        """提取OpenRouter响应元数据"""
        metadata = {
            'provider': 'openrouter',
            'model': self.model_config.name,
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
        """检查是否支持指定的模型"""
        return model_name.lower() in [model.lower() for model in self.SUPPORTED_MODELS]
    
    def get_supported_models(self) -> List[str]:
        """获取支持的模型列表"""
        return self.SUPPORTED_MODELS.copy()
    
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