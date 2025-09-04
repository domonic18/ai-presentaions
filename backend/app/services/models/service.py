"""
AI 模型管理服务（按业务域 models 划分）

- 提供模型配置的查询与CRUD
- 提供可用模型列表与默认模型查询（封装 PresentationAIService）
"""

from typing import Any, Dict, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update

from app.core.config import settings
from app.core.logging import get_logger
from app.models.ai_model import AIModel
from app.repositories.ai_model import AIModelRepository
from app.schemas.ai_model import AIModelCreate, AIModelUpdate
from app.services.ai.presentation_ai_service import PresentationAIService
from app.utils.cuid import generate_cuid
from app.utils.crypto import encrypt_string


logger = get_logger(__name__)


class ModelService:
    """AI 模型管理服务"""

    async def get_available_models(
        self,
        *,
        model_type: Optional[str],
        current_user_id: str,
    ) -> Dict[str, Any]:
        """获取可用AI模型列表，支持按类型过滤。"""
        try:
            ai_service = PresentationAIService()
            models = ai_service.get_available_models()

            # 清洗 defaults，移除为 None 或非字符串的值，避免接口返回 None 触发断言
            if isinstance(models, dict) and isinstance(models.get("defaults"), dict):
                cleaned_defaults: Dict[str, str] = {
                    k: v for k, v in models["defaults"].items() if isinstance(v, str) and v
                }
                models["defaults"] = cleaned_defaults

            if model_type:
                if model_type == "text":
                    filtered = models.get("text_models", [])
                elif model_type == "image":
                    filtered = models.get("image_models", [])
                elif model_type == "embedding":
                    filtered = models.get("embedding_models", [])
                else:
                    filtered = []

                logger.info(
                    message="获取AI模型列表（按类型过滤）",
                    extra_data={"model_type": model_type, "count": len(filtered)},
                    user_id=current_user_id,
                    operation="get_models_filtered",
                )
                return {"models": filtered, "type": model_type}

            logger.info(
                message="获取完整AI模型配置",
                extra_data={
                    "model_count": {
                        "text": len(models.get("text_models", [])),
                        "image": len(models.get("image_models", [])),
                        "embedding": len(models.get("embedding_models", [])),
                    }
                },
                user_id=current_user_id,
                operation="get_all_models",
            )
            return models

        except Exception as e:
            logger.error(
                message="获取模型配置失败",
                extra_data={"error": str(e), "model_type": model_type},
                user_id=current_user_id,
                operation="get_models_failed",
                exception=e,
            )
            if model_type:
                return {"models": [], "type": model_type}
            return {
                "text_models": [],
                "image_models": [],
                "embedding_models": [],
                "defaults": {},
            }

    async def get_default_models(self, *, current_user_id: str) -> Dict[str, Any]:
        try:
            ai_service = PresentationAIService()
            models = ai_service.get_available_models()
            # 仅返回有效的字符串默认值
            raw_defaults = models.get("defaults", {}) if isinstance(models, dict) else {}
            defaults: Dict[str, str] = {
                k: v for k, v in raw_defaults.items() if isinstance(v, str) and v
            }
            logger.info(
                message="获取默认模型配置",
                extra_data={"defaults": defaults},
                user_id=current_user_id,
                operation="get_default_models",
            )
            return {"defaults": defaults}
        except Exception as e:
            logger.error(
                message="获取默认模型配置失败",
                extra_data={"error": str(e)},
                user_id=current_user_id,
                operation="get_default_models_failed",
                exception=e,
            )
            return {"defaults": {}}

    async def list_models(self, db: AsyncSession, model_type: Optional[str]) -> List[AIModel]:
        repo = AIModelRepository(db)
        return await repo.list(model_type)

    async def get_model_by_name(self, db: AsyncSession, name: str) -> Optional[AIModel]:
        repo = AIModelRepository(db)
        return await repo.get_by_name(name)

    async def create_model(self, db: AsyncSession, payload: AIModelCreate) -> AIModel:
        repo = AIModelRepository(db)
        exists = await repo.get_by_name(payload.name)
        if exists:
            raise ValueError("模型名称已存在")

        model = AIModel(
            id=generate_cuid(),
            model_type=payload.model_type,
            name=payload.name,
            provider=payload.provider,
            base_url=payload.base_url,
            description=payload.description,
            enabled=payload.enabled,
            is_default=payload.is_default,
            temperature=payload.temperature,
            max_tokens=payload.max_tokens,
            quality=payload.quality,
            size=payload.size,
            encrypted_api_key=(
                encrypt_string(payload.api_key, settings.models_encryption_key)
                if payload.api_key and settings.models_encryption_key
                else None
            ),
        )
        
        # 处理默认模型互斥逻辑
        if payload.is_default:
            # 清除同类型其他模型的默认标记
            await db.execute(
                update(AIModel)
                .where(AIModel.model_type == payload.model_type)
                .values(is_default=False)
            )
        
        created = await repo.create(model)
        return created

    async def update_model(self, db: AsyncSession, name: str, payload: AIModelUpdate) -> Optional[AIModel]:
        repo = AIModelRepository(db)
        update_dict = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
        if "api_key" in update_dict:
            api_key = update_dict.pop("api_key")
            if api_key:
                update_dict["encrypted_api_key"] = encrypt_string(api_key, settings.models_encryption_key)
        updated = await repo.update(name, update_dict)
        return updated

    async def delete_model(self, db: AsyncSession, name: str) -> None:
        repo = AIModelRepository(db)
        await repo.delete(name)
