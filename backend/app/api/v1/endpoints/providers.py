"""
提供商配置API端点
提供统一的提供商配置信息，避免前后端配置重复
"""

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any, List

from app.core.provider_config import provider_config

router = APIRouter()


@router.get("/providers", response_model=Dict[str, Any])
async def get_providers_config():
    """
    获取提供商配置信息
    
    返回统一的提供商配置，包括映射关系和元数据
    """
    try:
        config = provider_config.load_config()
        return {
            "success": True,
            "data": config
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取提供商配置失败: {str(e)}")


@router.get("/providers/frontend", response_model=List[str])
async def get_frontend_providers():
    """
    获取前端显示的提供商列表
    """
    try:
        providers = provider_config.get_frontend_providers()
        return providers
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取前端提供商列表失败: {str(e)}")


@router.get("/providers/mapping", response_model=Dict[str, str])
async def get_provider_mappings():
    """
    获取提供商映射关系
    
    返回前端显示名称到后端类型的映射
    """
    try:
        mappings = provider_config.get_all_provider_mappings()
        return mappings
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取提供商映射失败: {str(e)}")


@router.get("/providers/metadata/{provider_type}", response_model=Dict[str, Any])
async def get_provider_metadata(provider_type: str):
    """
    获取特定提供商的元数据
    
    Args:
        provider_type: 提供商类型 (openai, qwen等)
    """
    try:
        metadata = provider_config.get_provider_metadata(provider_type)
        return {
            "success": True,
            "data": metadata
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"提供商 {provider_type} 的元数据不存在")


@router.get("/providers/resolve/{provider_name}")
async def resolve_provider_type(provider_name: str):
    """
    解析提供商名称到实际类型
    
    Args:
        provider_name: 前端显示的提供商名称
    """
    try:
        provider_type = provider_config.get_provider_type(provider_name)
        return {
            "success": True,
            "data": {
                "provider_name": provider_name,
                "provider_type": provider_type,
                "metadata": provider_config.get_provider_metadata(provider_type)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"解析提供商类型失败: {str(e)}")