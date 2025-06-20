"""
数据库连接和会话管理模块
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

# 创建同步数据库引擎（用于数据库初始化和测试）
sync_engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=settings.app_debug and getattr(settings, 'db_echo', False),
)

# 创建同步会话工厂（用于数据库初始化和测试）
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)

# 创建异步数据库引擎（用于API操作）
async_engine = create_async_engine(
    settings.async_database_url,
    pool_pre_ping=True,
    pool_recycle=300,
    echo=settings.app_debug and getattr(settings, 'db_echo', False),
)

# 创建异步会话工厂（用于API操作）
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False  # 重要：避免在事务提交后访问属性时出现问题
)

# 创建基础模型类
Base = declarative_base()

# 为了兼容性，保留engine别名
engine = sync_engine


async def get_db():
    """获取异步数据库会话依赖"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close() 