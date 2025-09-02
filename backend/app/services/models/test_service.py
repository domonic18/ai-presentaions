"""
模型测试服务（按业务域 models 划分）

- 为已保存模型与临时配置提供真实联调测试
- 统一封装不同模型类型（text/image/embedding）的测试逻辑
"""

from typing import Any, Dict, Optional
import time

from app.core.config import settings
from app.models.ai_model import AIModel
from app.utils.crypto import decrypt_string


class ModelTestService:
    """模型测试服务"""

    async def test_saved_model(self, model: AIModel) -> Dict[str, Any]:
        if not model.enabled:
            raise Exception("模型已禁用，无法测试")
        if not getattr(model, "encrypted_api_key", None):
            raise Exception("缺少API密钥")
        if not settings.models_encryption_key:
            raise Exception("服务端未配置模型加密密钥")

        api_key = decrypt_string(model.encrypted_api_key, settings.models_encryption_key)
        base_url = model.base_url
        
        # 清理base_url：去除前后空格
        if base_url:
            base_url = base_url.strip()
        
        # 确保base_url包含协议前缀
        if base_url and not base_url.startswith(('http://', 'https://')):
            base_url = f"https://{base_url}"

        if model.model_type == "text":
            return await self._test_text(
                name=model.name,
                base_url=base_url,
                api_key=api_key,
                temperature=model.temperature,
                max_tokens=model.max_tokens,
            )
        if model.model_type == "image":
            return await self._test_image(
                name=model.name,
                base_url=base_url,
                api_key=api_key,
                quality=model.quality,
                size=model.size,
            )
        if model.model_type == "embedding":
            return await self._test_embedding(
                name=model.name,
                base_url=base_url,
                api_key=api_key,
            )
        raise Exception(f"不支持的模型类型: {model.model_type}")

    async def test_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        model_type = config.get("model_type")
        name = config.get("name") or ""
        base_url = config.get("base_url")
        api_key = config.get("api_key")

        if not base_url:
            raise Exception("缺少 base_url 配置")
        if not api_key:
            raise Exception("缺少API密钥")
            
        # 清理base_url：去除前后空格
        base_url = base_url.strip()
        
        # 确保base_url包含协议前缀
        if base_url and not base_url.startswith(('http://', 'https://')):
            base_url = f"https://{base_url}"

        if model_type == "text":
            return await self._test_text(
                name=name or "gpt-3.5-turbo",
                base_url=base_url,
                api_key=api_key,
                temperature=config.get("temperature", 0.3),
                max_tokens=config.get("max_tokens", 8192),
            )
        if model_type == "image":
            return await self._test_image(
                name=name or "dall-e-3",
                base_url=base_url,
                api_key=api_key,
                quality=config.get("quality", "standard"),
                size=config.get("size", "1024x1024"),
            )
        if model_type == "embedding":
            return await self._test_embedding(
                name=name or "text-embedding-ada-002",
                base_url=base_url,
                api_key=api_key,
            )
        raise Exception(f"不支持的模型类型: {model_type}")

    async def _test_text(
        self,
        *,
        name: str,
        base_url: str,
        api_key: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        from openai import AsyncOpenAI
        import openai

        client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=30.0)
        start_time = time.time()
        try:
            resp = await client.chat.completions.create(
                model=name,
                messages=[
                    {
                        "role": "user",
                        "content": "Hello, this is a test message. Please respond with 'Test successful'.",
                    }
                ],
                temperature=0.3 if temperature is None else temperature,
                max_tokens=min(max_tokens or 256, 256),
            )
        except openai.AuthenticationError:
            raise Exception("API密钥无效或已过期")
        except openai.NotFoundError:
            raise Exception("模型不存在或无法访问")
        except openai.RateLimitError:
            raise Exception("API调用频率超限")
        except openai.APIError as e:  # type: ignore[attr-defined]
            raise Exception(f"API调用失败: {str(e)}")

        latency_ms = int((time.time() - start_time) * 1000)
        content = resp.choices[0].message.content if resp.choices else ""
        usage = getattr(resp, "usage", None)
        return {
            "type": "text",
            "test_prompt": "Hello, this is a test message. Please respond with 'Test successful'.",
            "response": content,
            "latency_ms": latency_ms,
            "tokens_used": getattr(usage, "total_tokens", 0) if usage else 0,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "model_name": name,
            "base_url": base_url,
            "test_successful": "Test successful" in (content or ""),
        }

    async def _test_image(
        self,
        *,
        name: str,
        base_url: str,
        api_key: str,
        quality: Optional[str] = None,
        size: Optional[str] = None,
    ) -> Dict[str, Any]:
        from openai import AsyncOpenAI
        import openai

        client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=60.0)
        start_time = time.time()
        try:
            resp = await client.images.generate(
                model=name,
                prompt="A simple test image - a red circle on white background",
                size=size or "1024x1024",
                quality=quality or "standard",
                n=1,
            )
        except openai.AuthenticationError:
            raise Exception("API密钥无效或已过期")
        except openai.NotFoundError:
            raise Exception("模型不存在或无法访问")
        except openai.RateLimitError:
            raise Exception("API调用频率超限")
        except openai.APIError as e:  # type: ignore[attr-defined]
            raise Exception(f"API调用失败: {str(e)}")

        latency_ms = int((time.time() - start_time) * 1000)
        if not resp.data:
            raise Exception("图像生成失败，未获得响应数据")
        image_url = resp.data[0].url
        return {
            "type": "image",
            "test_prompt": "A simple test image - a red circle on white background",
            "status": "generated",
            "latency_ms": latency_ms,
            "image_size": size or "1024x1024",
            "quality": quality or "standard",
            "model_name": name,
            "base_url": base_url,
            "image_url": image_url,
            "test_successful": True,
        }

    async def _test_embedding(
        self,
        *,
        name: str,
        base_url: str,
        api_key: str,
    ) -> Dict[str, Any]:
        from openai import AsyncOpenAI
        import openai

        client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=30.0)
        start_time = time.time()
        try:
            resp = await client.embeddings.create(
                model=name,
                input="Hello, this is a test message for embedding.",
            )
        except openai.AuthenticationError:
            raise Exception("API密钥无效或已过期")
        except openai.NotFoundError:
            raise Exception("模型不存在或无法访问")
        except openai.RateLimitError:
            raise Exception("API调用频率超限")
        except openai.APIError as e:  # type: ignore[attr-defined]
            raise Exception(f"API调用失败: {str(e)}")

        latency_ms = int((time.time() - start_time) * 1000)
        if not resp.data:
            raise Exception("向量化失败，未获得响应数据")
        embedding = resp.data[0].embedding
        dimensions = len(embedding) if embedding else 0
        return {
            "type": "embedding",
            "test_text": "Hello, this is a test message for embedding.",
            "embedding_dimensions": dimensions,
            "latency_ms": latency_ms,
            "model_name": name,
            "base_url": base_url,
            "test_successful": dimensions > 0,
        }
