"""
系统配置相关的API路由
提供前端获取系统配置信息的功能
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.core.logging import get_logger
from app.models.user import User
from app.core.config import settings
from app.schemas.common import StandardResponse

router = APIRouter()
logger = get_logger(__name__)


@router.get(
    "/",
    response_model=StandardResponse,
    summary="获取系统配置",
    description="获取前端需要的系统配置信息"
)
async def get_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> StandardResponse:
    """
    获取系统配置信息
    
    Args:
        current_user: 当前认证用户
        db: 数据库会话
        
    Returns:
        StandardResponse: 包含系统配置信息的响应
    """
    try:
        logger.info(
            "获取系统配置请求",
            extra_data={"user_id": current_user.id},
            user_id=current_user.id,
            operation="get_config"
        )
        
        # 返回前端需要的配置信息
        config_data = {
            "max_batch_upload_count": settings.max_batch_upload_count,
            "max_image_size": settings.max_image_size,
            "image_formats": settings.image_formats.split(","),
            "allowed_extensions": settings.allowed_extensions.split(",")
        }
        
        logger.info(
            "返回系统配置成功",
            extra_data={"config_keys": list(config_data.keys())},
            user_id=current_user.id,
            operation="get_config_success"
        )
        
        return StandardResponse(
            status="success",
            message="获取系统配置成功",
            data=config_data
        )
        
    except Exception as e:
        logger.error(
            "获取系统配置失败",
            extra_data={
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            user_id=current_user.id,
            exception=e
        )
        
        return StandardResponse(
            status="error",
            message="获取系统配置失败",
            data={}
        )