"""
pytest配置文件
使用真实PostgreSQL数据库进行测试
"""

import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash
from app.db.database import get_db
from app.models.user import User
from app.models.presentation import Presentation
from tests.test_database import (
    create_test_database, 
    setup_test_database, 
    truncate_test_tables,
    get_test_engine
)

# 强制设置测试环境变量，确保使用测试数据库
os.environ["DB_NAME"] = "ai_ppt_test_db"

# 重新加载设置以确保使用测试数据库
import importlib
import app.core.config
importlib.reload(app.core.config)
from app.core.config import settings as test_settings

# 重新创建数据库引擎以使用测试数据库
import app.db.database
app.db.database.engine = create_engine(test_settings.test_database_url)
app.db.database.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=app.db.database.engine)


@pytest.fixture(scope="session")
def test_engine():
    """创建测试数据库引擎"""
    # 确保测试数据库存在
    try:
        create_test_database()
        setup_test_database()
    except Exception as e:
        print(f"测试数据库设置失败: {e}")
        raise
        
    engine = get_test_engine()
    yield engine
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(test_engine):
    """
    创建数据库会话
    每个测试函数都会获得一个独立的连接和事务
    """
    connection = test_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(autocommit=False, autoflush=False, bind=connection)()
    
    yield session
    
    # 测试结束后清理
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(test_engine):
    """
    创建测试客户端
    确保FastAPI应用使用测试数据库
    """
    # 先清理测试数据
    truncate_test_tables()
    
    from main import app
    
    # 创建测试数据库会话工厂
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    
    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    # 覆盖应用的数据库依赖，确保使用测试数据库
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
        
    # 清理依赖覆盖
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db_session):
    """
    创建测试用户
    返回用户对象，不包含认证令牌
    """
    user = User(
        email="testuser@example.com",
        full_name="测试用户",
        hashed_password=get_password_hash("testpassword123"),
        is_active=True
    )
    
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    return user


@pytest.fixture
def authenticated_user(test_user):
    """
    创建已认证的测试用户
    返回 (用户对象, 访问令牌) 元组
    """
    access_token = create_access_token(subject=test_user.email)
    return test_user, access_token


@pytest.fixture
def auth_headers(authenticated_user):
    """
    创建认证请求头
    返回包含Bearer令牌的headers字典
    """
    user, access_token = authenticated_user
    return {"Authorization": f"Bearer {access_token}"}


@pytest.fixture
def test_presentation(db_session, test_user):
    """
    创建测试幻灯片
    """
    presentation = Presentation(
        title="测试幻灯片",
        description="这是一个测试幻灯片",
        user_id=test_user.id,
        theme_id="default"
    )
    
    db_session.add(presentation)
    db_session.commit()
    db_session.refresh(presentation)
    
    return presentation


# 测试用例分组标记
def pytest_configure(config):
    """配置pytest标记"""
    config.addinivalue_line(
        "markers", "auth: 认证相关测试"
    )
    config.addinivalue_line(
        "markers", "users: 用户管理测试"
    )
    config.addinivalue_line(
        "markers", "presentations: 幻灯片管理测试"
    )
    config.addinivalue_line(
        "markers", "files: 文件上传测试"
    )


# 测试会话级别的数据清理（用于集成测试）
@pytest.fixture(scope="session")
def clean_test_database():
    """
    会话级别的数据库清理
    用于需要完全清理数据库的集成测试
    """ 