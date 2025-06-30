"""
API路由聚合模块
将所有v1版本的路由统一注册
"""

from fastapi import APIRouter

from app.api.v1.endpoints import auth, files, presentations, slides, users, models, icons, generation, themes

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(presentations.router, prefix="/presentations", tags=["演示文稿"])
api_router.include_router(slides.router, prefix="/slides", tags=["幻灯片"])
api_router.include_router(generation.router, prefix="/generate", tags=["AI生成"])
api_router.include_router(files.router, prefix="/files", tags=["文件"])
api_router.include_router(models.router, prefix="/models", tags=["AI模型"])
api_router.include_router(themes.router, prefix="/themes", tags=["主题"])
api_router.include_router(icons.router, prefix="/icons", tags=["图标"]) 