#!/bin/bash

# 设置macOS兼容性环境变量
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES

# 进入backend目录
cd "$(dirname "$0")"

# 启动Celery worker，使用线程池避免macOS fork问题
celery -A app.core.celery_app worker \
    --loglevel=info \
    --pool=threads \
    --concurrency=4 \
    --without-gossip \
    --without-mingle \
    --without-heartbeat 