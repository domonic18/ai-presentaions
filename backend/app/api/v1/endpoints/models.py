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
from app.db.database import get_db
from app.repositories.ai_model import AIModelRepository
from app.schemas.ai_model import AIModelCreate, AIModelUpdate, AIModelOut
from app.models.ai_model import AIModel
from app.utils.cuid import generate_cuid
from app.core.config import settings
from app.utils.crypto import encrypt_string
from app.services.ai.model_test_service import AIModelTestService
from app.services.ai.ai_model_service import AIModelService

router = APIRouter()
logger = get_logger(__name__)


@router.get("/")
async def get_available_models_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 带尾部斜杠"""
    service = AIModelService()
    return await service.get_available_models(model_type=model_type, current_user_id=str(current_user.id))


@router.get("")
async def get_available_models_no_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 不带尾部斜杠"""
    service = AIModelService()
    return await service.get_available_models(model_type=model_type, current_user_id=str(current_user.id))


@router.get("/defaults")
async def get_default_models(
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取默认模型配置"""
    service = AIModelService()
    return await service.get_default_models(current_user_id=str(current_user.id))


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
    service = AIModelService()
    return await service.list_models(db, model_type)


@router.post("/admin", response_model=AIModelOut)
async def create_model(
    payload: AIModelCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    service = AIModelService()
    try:
        return await service.create_model(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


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
    
    service = AIModelService()
    model = await service.get_model_by_name(db, decoded_name)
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
    
    service = AIModelService()
    updated = await service.update_model(db, decoded_name, payload)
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
    
    service = AIModelService()
    await service.delete_model(db, decoded_name)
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
        service = AIModelService()
        model = await service.get_model_by_name(db, decoded_name)
        if not model:
            raise HTTPException(status_code=404, detail=f"模型不存在: {decoded_name}")
        
        if not model.enabled:
            raise HTTPException(status_code=400, detail="模型已禁用，无法测试")
        
        # 委托给测试服务
        test_service = AIModelTestService()
        test_result = await test_service.test_saved_model(model)
        
        return {
            "success": bool(test_result.get("test_successful", True)) if isinstance(test_result, dict) else True,
            "message": "模型测试成功" if bool(test_result.get("test_successful", True)) else "模型测试未通过",
            "model_name": model.name,
            "model_type": model.model_type,
            "base_url": getattr(model, "base_url", None),
            "test_result": test_result,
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
        
        # 将API密钥添加到payload中
        api_key = payload.get("api_key")
        if not api_key:
            raise HTTPException(status_code=400, detail="缺少API密钥")
        payload["api_key"] = api_key
        
        # 委托给服务
        service = AIModelTestService()
        test_result = await service.test_config(payload)
        
        return {
            "success": bool(test_result.get("test_successful", True)) if isinstance(test_result, dict) else True,
            "message": "模型配置测试成功" if bool(test_result.get("test_successful", True)) else "模型配置测试未通过",
            "model_type": model_type,
            "provider": provider,
            "base_url": base_url,
            "test_result": test_result,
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