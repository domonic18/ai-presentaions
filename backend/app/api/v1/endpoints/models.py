"""
AI模型配置相关的API路由
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Query

from app.core.logging import get_logger

router = APIRouter()
logger = get_logger(__name__)


@router.get("/")
async def get_available_models(
    model_type: Optional[str] = Query(None, description="模型类型 (text, image)")
) -> Dict[str, Any]:
    """获取可用AI模型"""
    
    # TODO: 在实际实现中，这里会从配置文件或数据库中读取可用模型
    # 当前返回模拟数据以匹配API文档格式
    
    all_models = [
        {
            "name": "GPT-4o",
            "type": "text",
            "provider": "OpenAI",
            "capabilities": ["generation", "analysis"],
            "cost_per_token": 0.00003,
            "max_tokens": 128000,
            "is_available": True
        },
        {
            "name": "GPT-3.5-Turbo",
            "type": "text",
            "provider": "OpenAI",
            "capabilities": ["generation"],
            "cost_per_token": 0.000002,
            "max_tokens": 16385,
            "is_available": True
        },
        {
            "name": "DALL-E-3",
            "type": "image",
            "provider": "OpenAI",
            "supported_sizes": ["1024x1024", "1792x1024"],
            "cost_per_image": 0.040,
            "is_available": True
        },
        {
            "name": "DALL-E-2",
            "type": "image",
            "provider": "OpenAI",
            "supported_sizes": ["1024x1024", "512x512", "256x256"],
            "cost_per_image": 0.020,
            "is_available": True
        }
    ]
    
    # 根据类型过滤
    if model_type:
        filtered_models = [model for model in all_models if model["type"] == model_type]
    else:
        filtered_models = all_models
    
    logger.info(
        message="获取AI模型列表",
        extra_data={"model_type": model_type, "count": len(filtered_models)},
        operation="get_models"
    )
    
    return {
        "models": filtered_models
    } 