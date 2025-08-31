"""
AI模型配置相关的API路由
采用薄路由、重服务的架构设计
"""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Query, Depends, HTTPException, Path, Body
from sqlalchemy.ext.asyncio import AsyncSession
from urllib.parse import unquote

from app.core.deps import get_current_user
from app.core.logging import get_logger
from app.models.user import User
from app.db.database import get_db
from app.schemas.ai_model import AIModelCreate, AIModelUpdate, AIModelOut
from app.services.models.handler import ModelHandler

router = APIRouter()
logger = get_logger(__name__)


@router.get("/")
async def get_available_models_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 带尾部斜杠"""
    handler = ModelHandler()
    return await handler.handle_get_available_models(
        model_type=model_type,
        user_id=str(current_user.id)
    )


@router.get("")
async def get_available_models_no_slash(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image, embedding)"),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取可用AI模型列表 - 不带尾部斜杠"""
    handler = ModelHandler()
    return await handler.handle_get_available_models(
        model_type=model_type,
        user_id=str(current_user.id)
    )


@router.get("/defaults")
async def get_default_models(
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """获取默认模型配置"""
    handler = ModelHandler()
    return await handler.handle_get_default_models(user_id=str(current_user.id))


# ==== Admin CRUD ==== #

@router.get("/admin", response_model=list[AIModelOut])
async def list_models(
    model_type: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取模型列表（管理员）"""
    # 简单的管理员校验
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    handler = ModelHandler()
    return await handler.handle_list_models(
        model_type=model_type,
        user_id=str(current_user.id),
        db=db
    )


@router.post("/admin", response_model=AIModelOut)
async def create_model(
    payload: AIModelCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """创建模型（管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    handler = ModelHandler()
    try:
        return await handler.handle_create_model(
            payload=payload,
            user_id=str(current_user.id),
            db=db
        )
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.get("/admin/{name:path}", response_model=AIModelOut)
async def get_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取单个模型信息（管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    
    handler = ModelHandler()
    return await handler.handle_get_model_by_name(
        model_name=decoded_name,
        user_id=str(current_user.id),
        db=db
    )


@router.put("/admin/{name:path}", response_model=AIModelOut)
async def update_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    payload: AIModelUpdate = Body(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """更新模型（管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    
    handler = ModelHandler()
    return await handler.handle_update_model(
        model_name=decoded_name,
        payload=payload,
        user_id=str(current_user.id),
        db=db
    )


@router.delete("/admin/{name:path}")
async def delete_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除模型（管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    
    handler = ModelHandler()
    await handler.handle_delete_model(
        model_name=decoded_name,
        user_id=str(current_user.id),
        db=db
    )
    return {"success": True}


@router.post("/admin/{name:path}/test")
async def test_model(
    name: str = Path(..., description="模型名称（支持包含路径分隔符）"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """测试模型是否可用（管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    # 解码 URL 编码的模型名称
    decoded_name = unquote(name)
    
    handler = ModelHandler()
    return await handler.handle_test_model(
        model_name=decoded_name,
        user_id=str(current_user.id),
        db=db
    )


@router.post("/test")
async def test_model_config(
    payload: dict = Body(...),
    current_user: User = Depends(get_current_user),
):
    """测试模型配置是否可用（用于新增模型时的测试，管理员）"""
    if not (getattr(current_user, "role", "USER") == "ADMIN" or getattr(current_user, "is_superuser", False)):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    
    handler = ModelHandler()
    return await handler.handle_test_model_config(
        payload=payload,
        user_id=str(current_user.id)
    )