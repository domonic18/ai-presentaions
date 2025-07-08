#!/usr/bin/env python3
"""
Celery Worker启动脚本
"""
import os
import sys

# 设置macOS兼容性环境变量
os.environ.setdefault("OBJC_DISABLE_INITIALIZE_FORK_SAFETY", "YES")

# 添加项目路径到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.celery_app import celery_app

if __name__ == "__main__":
    # 启动Celery worker，使用线程池
    celery_app.start([
        "worker",
        "--loglevel=info",
        "--pool=threads",  # 使用线程池
        "--concurrency=4",  # 4个线程
        "--without-gossip",  # 禁用gossip
        "--without-mingle",  # 禁用mingle
        "--without-heartbeat",  # 禁用心跳
    ]) 