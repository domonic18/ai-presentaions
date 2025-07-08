"""
图片清理任务
定期清理过期的本地图片文件和临时文件
"""
import asyncio
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any

from celery import Celery
from app.core.config import settings
from app.services.image_storage_service import image_storage_service
from app.core.logging import get_logger

logger = get_logger(__name__)

# 获取Celery应用实例
from app.core.celery_app import celery_app


@celery_app.task(bind=True, name="cleanup_expired_images")
def cleanup_expired_images_task(self, days_to_keep: int = 30):
    """
    清理过期图片文件任务
    
    Args:
        days_to_keep: 保留天数，默认30天
    """
    try:
        logger.info(
            "开始清理过期图片文件",
            extra_data={"days_to_keep": days_to_keep},
            operation="cleanup_expired_images_start"
        )
        
        # 运行异步清理函数
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # 如果事件循环正在运行，创建新任务
            task = asyncio.create_task(image_storage_service.cleanup_old_images(days_to_keep))
            # 等待任务完成（注意：这可能会阻塞）
            loop.run_until_complete(task)
        else:
            # 如果没有运行的事件循环，直接运行
            loop.run_until_complete(image_storage_service.cleanup_old_images(days_to_keep))
        
        logger.info(
            "过期图片文件清理完成",
            operation="cleanup_expired_images_success"
        )
        
        return {"success": True, "message": "图片清理任务完成"}
        
    except Exception as e:
        logger.error(
            "清理过期图片文件失败",
            extra_data={
                "days_to_keep": days_to_keep,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            operation="cleanup_expired_images_error",
            exception=e
        )
        
        # 重新抛出异常，让Celery记录失败
        raise e


@celery_app.task(bind=True, name="cleanup_temp_images")
def cleanup_temp_images_task(self, hours_to_keep: int = 24):
    """
    清理临时图片文件任务
    
    Args:
        hours_to_keep: 保留小时数，默认24小时
    """
    try:
        logger.info(
            "开始清理临时图片文件",
            extra_data={"hours_to_keep": hours_to_keep},
            operation="cleanup_temp_images_start"
        )
        
        # 清理临时图片目录
        temp_dir = Path(settings.workspace_dir) / "temp_images"
        if not temp_dir.exists():
            logger.info("临时图片目录不存在，跳过清理")
            return {"success": True, "message": "临时图片目录不存在"}
        
        cutoff_time = datetime.now() - timedelta(hours=hours_to_keep)
        cleaned_count = 0
        total_size = 0
        
        for file_path in temp_dir.rglob("*"):
            if file_path.is_file():
                try:
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    if file_mtime < cutoff_time:
                        file_size = file_path.stat().st_size
                        total_size += file_size
                        file_path.unlink()
                        cleaned_count += 1
                        logger.debug(f"删除临时文件: {file_path}")
                except Exception as e:
                    logger.warning(f"删除临时文件失败: {file_path}, 错误: {e}")
        
        logger.info(
            "临时图片文件清理完成",
            extra_data={
                "cleaned_count": cleaned_count,
                "total_size_mb": round(total_size / (1024 * 1024), 2)
            },
            operation="cleanup_temp_images_success"
        )
        
        return {
            "success": True,
            "message": f"清理了 {cleaned_count} 个临时文件",
            "cleaned_count": cleaned_count,
            "total_size_mb": round(total_size / (1024 * 1024), 2)
        }
        
    except Exception as e:
        logger.error(
            "清理临时图片文件失败",
            extra_data={
                "hours_to_keep": hours_to_keep,
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            operation="cleanup_temp_images_error",
            exception=e
        )
        
        # 重新抛出异常，让Celery记录失败
        raise e


@celery_app.task(bind=True, name="get_image_storage_stats")
def get_image_storage_stats_task(self):
    """
    获取图片存储统计信息任务
    """
    try:
        logger.info(
            "获取图片存储统计",
            operation="get_image_storage_stats_start"
        )
        
        stats = image_storage_service.get_storage_stats()
        
        logger.info(
            "图片存储统计获取完成",
            extra_data=stats,
            operation="get_image_storage_stats_success"
        )
        
        return {
            "success": True,
            "data": stats
        }
        
    except Exception as e:
        logger.error(
            "获取图片存储统计失败",
            extra_data={
                "exception_type": type(e).__name__,
                "exception_message": str(e)
            },
            operation="get_image_storage_stats_error",
            exception=e
        )
        
        # 重新抛出异常，让Celery记录失败
        raise e


# 定期任务配置（如果需要的话，可以通过celery beat配置）
def setup_periodic_tasks():
    """设置定期任务"""
    from celery.schedules import crontab
    
    # 每天凌晨2点清理过期图片
    celery_app.conf.beat_schedule = {
        'cleanup-expired-images': {
            'task': 'cleanup_expired_images',
            'schedule': crontab(hour=2, minute=0),  # 每天凌晨2点
            'args': (30,)  # 保留30天
        },
        'cleanup-temp-images': {
            'task': 'cleanup_temp_images', 
            'schedule': crontab(minute=0),  # 每小时整点
            'args': (24,)  # 保留24小时
        }
    }
    
    logger.info("图片清理定期任务已配置") 