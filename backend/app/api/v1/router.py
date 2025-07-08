"""
API路由聚合模块
将所有v1版本的路由统一注册
"""

from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth, files, presentations, users, models, icons, 
    generation, themes, documents, images, generated_images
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
api_router.include_router(images.router, prefix="/images", tags=["图片文件"])
api_router.include_router(generated_images.router, prefix="/generated-images", tags=["生成图片"])
api_router.include_router(icons.router, prefix="/icons", tags=["图标"]) 