"""
Celery应用配置
"""
import os
from celery import Celery

from app.core.config import settings

# 创建Celery应用
celery_app = Celery(
    "ai_ppt_backend",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.export_tasks"]
)

# Celery配置
celery_app.conf.update(
    # 任务序列化
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    
    # 移除特定队列路由，使用默认celery队列
    # task_routes={
    #     "export_presentation_to_pptx": {"queue": "export"},
    #     "cleanup_export_files": {"queue": "cleanup"},
    # },
    
    # 任务超时设置
    task_time_limit=300,  # 5分钟硬超时
    task_soft_time_limit=240,  # 4分钟软超时
    
    # 结果过期时间
    result_expires=3600,  # 1小时
    
    # macOS兼容性设置
    worker_pool="threads",  # 使用线程池而不是进程池
    worker_concurrency=4,   # 线程数量
    worker_prefetch_multiplier=1,
    
    # 避免fork问题
    worker_pool_restarts=True,
    
    # 任务确认设置
    task_acks_late=True,
    worker_disable_rate_limits=True,
)

# 设置环境变量以避免macOS fork问题
os.environ.setdefault("OBJC_DISABLE_INITIALIZE_FORK_SAFETY", "YES") 