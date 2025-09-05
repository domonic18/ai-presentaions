"""
API路由聚合模块
将所有v1版本的路由统一注册
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, files, presentations, users, models, icons, 
    generation, themes, documents, images, image_generation,
    image_upload, image_search, config, providers, stream
)

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(documents.router, prefix="/documents", tags=["文档"])
api_router.include_router(presentations.router, prefix="/presentations", tags=["演示文稿"])
api_router.include_router(generation.router, prefix="/generate", tags=["AI生成"])
api_router.include_router(files.router, prefix="/files", tags=["文件"])
api_router.include_router(models.router, prefix="/models", tags=["AI模型"])
api_router.include_router(themes.router, prefix="/themes", tags=["主题"])
# 图片管理相关路由 - 按功能拆分
api_router.include_router(images.router, prefix="/images", tags=["图片管理"])  # 基础管理功能
api_router.include_router(image_generation.router, prefix="/images", tags=["图片生成"])  # 图片生成功能  
api_router.include_router(image_upload.router, prefix="/images", tags=["图片上传"])  # 图片上传功能
api_router.include_router(image_search.router, prefix="/images", tags=["图片搜索"])  # 图片搜索功能
api_router.include_router(config.router, prefix="/config", tags=["系统配置"])  # 系统配置功能
api_router.include_router(providers.router, prefix="/providers", tags=["提供商配置"])  # 提供商配置功能
api_router.include_router(icons.router, prefix="/icons", tags=["图标"])
api_router.include_router(stream.router, prefix="/stream", tags=["流式生成"])  # 流式生成功能 