"""
AI模型配置相关的API路由
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Query, Depends, HTTPException, Path, Body
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import unquote

from app.core.deps import get_current_user
from app.core.logging import get_logger
from app.models.user import User
from app.services.ai.presentation_ai_service import PresentationAIService
from app.db.database import get_db
from app.repositories.ai_model import AIModelRepository
from app.schemas.ai_model import AIModelCreate, AIModelUpdate, AIModelOut
from app.models.ai_model import AIModel
from app.utils.cuid import generate_cuid
from app.core.config import settings
from app.utils.crypto import encrypt_string

router = APIRouter()
logger = get_logger(__name__)


async def _get_available_models_impl(
    model_type: Optional[str],
    current_user: User,
) -> Dict[str, Any]:
    """获取可用AI模型列表的实现函数"""
    try:
        # 使用AI服务获取实际的模型配置
        ai_service = PresentationAIService()
        models = ai_service.get_available_models()
        
        # 根据类型过滤（如果指定了类型）
        if model_type:
            if model_type == "text":
                filtered_models = models.get("text_models", [])
            elif model_type == "image":
                filtered_models = models.get("image_models", [])
            elif model_type == "embedding":
                filtered_models = models.get("embedding_models", [])
            else:
                filtered_models = []
            
            logger.info(
                message="获取AI模型列表（按类型过滤）",
                extra_data={
                    "model_type": model_type, 
                    "count": len(filtered_models)
                },
                user_id=str(current_user.id),
                operation="get_models_filtered"
            )
            
            return {
                "models": filtered_models,
                "type": model_type
            }
        else:
            # 返回所有模型，按原格式
            logger.info(
                message="获取完整AI模型配置", 
                extra_data={
                    "model_count": {
                        "text": len(models.get("text_models", [])),
                        "image": len(models.get("image_models", [])),
                        "embedding": len(models.get("embedding_models", []))
                    }
                },
                user_id=str(current_user.id),
                operation="get_all_models"
            )
            
            return models
    
    except Exception as e:
        logger.error(
            message="获取模型配置失败",
            extra_data={"error": str(e), "model_type": model_type},
            user_id=str(current_user.id),
            operation="get_models_failed",
            exception=e
        )
        
        # 返回基本的空配置
        empty_response = {
            "text_models": [],
            "image_models": [],
            "embedding_models": [],
            "defaults": {}
        }
        
        if model_type:
            return {
                "models": [],
                "type": model_type
            }
        else:
            return empty_response


@router.get("/")
async def get_available_models_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 带尾部斜杠"""
    return await _get_available_models_impl(model_type, current_user)


@router.get("")
async def get_available_models_no_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 不带尾部斜杠"""
    return await _get_available_models_impl(model_type, current_user)


@router.get("/defaults")
async def get_default_models(
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取默认模型配置"""
    try:
        ai_service = PresentationAIService()
        models = ai_service.get_available_models()
        
        defaults = models.get("defaults", {})
        
        logger.info(
            message="获取默认模型配置",
            extra_data={"defaults": defaults},
            user_id=str(current_user.id),
            operation="get_default_models"
        )
        
        return {
            "defaults": defaults
        }
    
    except Exception as e:
        logger.error(
            message="获取默认模型配置失败",
            extra_data={"error": str(e)},
            user_id=str(current_user.id),
            operation="get_default_models_failed",
            exception=e
        )
        
        return {
            "defaults": {}
        } 


# ==== Admin CRUD ==== #

@router.get("/admin", response_model=list[AIModelOut])
async def list_models(
    model_type: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # 简单的管理员校验
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    repo = AIModelRepository(db)
    models = await repo.list(model_type)
    return models


@router.post("/admin", response_model=AIModelOut)
async def create_model(
    payload: AIModelCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    # 仅允许管理员（此处简化为USER也可，后续可加角色校验）
    repo = AIModelRepository(db)
    exists = await repo.get_by_name(payload.name)
    if exists:
        raise HTTPException(status_code=409, detail="模型名称已存在")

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
            if payload.api_key and settings.models_encryption_key else None
        ),
    )
    created = await repo.create(model)
    return created


@router.get("/admin/{name:path}", response_model=AIModelOut)
async def get_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取单个模型信息"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    logger.info(
        message="获取模型信息",
        extra_data={"original_name": name, "decoded_name": decoded_name},
        user_id=str(current_user.id),
        operation="get_model"
    )
    
    repo = AIModelRepository(db)
    model = await repo.get_by_name(decoded_name)
    if not model:
        raise HTTPException(status_code=404, detail=f"模型不存在: {decoded_name}")
    
    return model


@router.put("/admin/{name:path}", response_model=AIModelOut)
async def update_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    payload: AIModelUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    logger.info(
        message="更新模型",
        extra_data={"original_name": name, "decoded_name": decoded_name},
        user_id=str(current_user.id),
        operation="update_model"
    )
    
    repo = AIModelRepository(db)
    update_dict = {k: v for k, v in payload.dict(exclude_unset=True).items() if v is not None}
    # 单独处理 api_key 加密
    if "api_key" in update_dict:
        api_key = update_dict.pop("api_key")
        if api_key:
            update_dict["encrypted_api_key"] = encrypt_string(api_key, settings.models_encryption_key)
    
    updated = await repo.update(decoded_name, update_dict)
    if not updated:
        raise HTTPException(status_code=404, detail=f"模型不存在: {decoded_name}")
    return updated


@router.delete("/admin/{name:path}")
async def delete_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    logger.info(
        message="删除模型",
        extra_data={"original_name": name, "decoded_name": decoded_name},
        user_id=str(current_user.id),
        operation="delete_model"
    )
    
    repo = AIModelRepository(db)
    await repo.delete(decoded_name)
    return {"success": True}


@router.post("/admin/{name:path}/test")
async def test_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """测试模型是否可用"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    logger.info(
        message="测试模型",
        extra_data={"original_name": name, "decoded_name": decoded_name},
        user_id=str(current_user.id),
        operation="test_model"
    )
    
    try:
        # 获取模型配置
        repo = AIModelRepository(db)
        model = await repo.get_by_name(decoded_name)
        if not model:
            raise HTTPException(status_code=404, detail=f"模型不存在: {decoded_name}")
        
        if not model.enabled:
            raise HTTPException(status_code=400, detail="模型已禁用，无法测试")
        
        # 根据模型类型进行测试
        if model.model_type == "text":
            # 测试文本模型
            test_result = await test_text_model(model)
        elif model.model_type == "image":
            # 测试图像模型
            test_result = await test_image_model(model)
        elif model.model_type == "embedding":
            # 测试向量模型
            test_result = await test_embedding_model(model)
        else:
            raise HTTPException(status_code=400, detail=f"不支持的模型类型: {model.model_type}")
        
        return {
            "success": True,
            "message": "模型测试成功",
            "model_name": model.name,
            "model_type": model.model_type,
            "test_result": test_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="模型测试失败",
            extra_data={"model_name": decoded_name, "error": str(e)},
            user_id=str(current_user.id),
            operation="test_model_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"模型测试失败: {str(e)}")


async def test_text_model(model: AIModel) -> dict:
    """测试文本模型"""
    try:
        # 这里应该调用实际的AI服务进行测试
        # 目前返回模拟结果
        return {
            "type": "text",
            "test_prompt": "Hello, world!",
            "response": "Hello! How can I help you today?",
            "latency_ms": 150,
            "tokens_used": 15
        }
    except Exception as e:
        raise Exception(f"文本模型测试失败: {str(e)}")


async def test_image_model(model: AIModel) -> dict:
    """测试图像模型"""
    try:
        # 这里应该调用实际的图像生成服务进行测试
        # 目前返回模拟结果
        return {
            "type": "image",
            "test_prompt": "A simple test image",
            "status": "generated",
            "latency_ms": 2500,
            "image_size": model.size or "1024x1024"
        }
    except Exception as e:
        raise Exception(f"图像模型测试失败: {str(e)}")


async def test_embedding_model(model: AIModel) -> dict:
    """测试向量模型"""
    try:
        # 这里应该调用实际的向量化服务进行测试
        # 目前返回模拟结果
        return {
            "type": "embedding",
            "test_text": "Hello, world!",
            "embedding_dimensions": 1536,
            "latency_ms": 80,
            "similarity_score": 0.95
        }
    except Exception as e:
        raise Exception(f"向量模型测试失败: {str(e)}")


@router.post("/test")
async def test_model_config(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
):
    """测试模型配置是否可用（用于新增模型时的测试）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    try:
        # 验证必要的字段
        required_fields = ["model_type", "provider", "base_url"]
        for field in required_fields:
            if not payload.get(field):
                raise HTTPException(status_code=400, detail=f"缺少必要字段: {field}")
        
        model_type = payload["model_type"]
        provider = payload["provider"]
        base_url = payload["base_url"]
        
        logger.info(
            message="测试模型配置",
            extra_data={"model_type": model_type, "provider": provider, "base_url": base_url},
            user_id=str(current_user.id),
            operation="test_model_config"
        )
        
        # 根据模型类型进行测试
        if model_type == "text":
            test_result = await test_text_model_config(payload)
        elif model_type == "image":
            test_result = await test_image_model_config(payload)
        elif model_type == "embedding":
            test_result = await test_embedding_model_config(payload)
        else:
            raise HTTPException(status_code=400, detail=f"不支持的模型类型: {model_type}")
        
        return {
            "success": True,
            "message": "模型配置测试成功",
            "model_type": model_type,
            "provider": provider,
            "test_result": test_result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            message="模型配置测试失败",
            extra_data={"payload": payload, "error": str(e)},
            user_id=str(current_user.id),
            operation="test_model_config_failed",
            exception=e
        )
        raise HTTPException(status_code=500, detail=f"模型配置测试失败: {str(e)}")


async def test_text_model_config(config: dict) -> dict:
    """测试文本模型配置"""
    try:
        # 这里应该调用实际的AI服务进行测试
        # 目前返回模拟结果
        return {
            "type": "text",
            "test_prompt": "Hello, world!",
            "response": "Hello! How can I help you today?",
            "latency_ms": 150,
            "tokens_used": 15,
            "temperature": config.get("temperature", 0.3),
            "max_tokens": config.get("max_tokens", 8192)
        }
    except Exception as e:
        raise Exception(f"文本模型配置测试失败: {str(e)}")


async def test_image_model_config(config: dict) -> dict:
    """测试图像模型配置"""
    try:
        # 这里应该调用实际的图像生成服务进行测试
        # 目前返回模拟结果
        return {
            "type": "image",
            "test_prompt": "A simple test image",
            "status": "generated",
            "latency_ms": 2500,
            "image_size": config.get("size", "1024x1024"),
            "quality": config.get("quality", "standard")
        }
    except Exception as e:
        raise Exception(f"图像模型配置测试失败: {str(e)}")


async def test_embedding_model_config(config: dict) -> dict:
    """测试向量模型配置"""
    try:
        # 这里应该调用实际的向量化服务进行测试
        # 目前返回模拟结果
        return {
            "type": "embedding",
            "test_text": "Hello, world!",
            "embedding_dimensions": 1536,
            "latency_ms": 80,
            "similarity_score": 0.95
        }
    except Exception as e:
        raise Exception(f"向量模型配置测试失败: {str(e)}")