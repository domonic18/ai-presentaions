"""
pytest配置文件
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import create_access_token, get_password_hash
from app.db.database import get_db
from main import app

# 测试数据库URL - 使用内存数据库
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建独立的测试模型
import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship, declarative_base

# 创建测试专用的Base
TestBase = declarative_base()

class TestUser(TestBase):
    """测试用户模型"""
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    preferences = Column(JSON, default=dict, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    presentations = relationship("TestPresentation", back_populates="user", cascade="all, delete-orphan")

class TestPresentation(TestBase):
    """测试演示文稿模型"""
    __tablename__ = "presentations"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    theme_id = Column(String(100), nullable=True)
    theme_settings = Column(JSON, default=dict, nullable=False)
    is_public = Column(Boolean, default=False, nullable=False)
    is_template = Column(Boolean, default=False, nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    user = relationship("TestUser", back_populates="presentations")
    slides = relationship("TestSlide", back_populates="presentation", cascade="all, delete-orphan", order_by="TestSlide.slide_index")

class TestSlide(TestBase):
    """测试幻灯片模型"""
    __tablename__ = "slides"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True)
    slide_index = Column(Integer, nullable=False, index=True)
    layout_type = Column(Integer, nullable=False, default=1)
    content = Column(JSON, default=dict, nullable=False)
    styles = Column(JSON, default=dict, nullable=False)
    presentation_id = Column(String(36), ForeignKey("presentations.id"), nullable=False, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    presentation = relationship("TestPresentation", back_populates="slides")


@pytest.fixture(scope="session")
def db_engine():
    """数据库引擎"""
    TestBase.metadata.create_all(bind=engine)
    yield engine
    TestBase.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """数据库会话"""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    """测试客户端"""
    def test_override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = test_override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def authenticated_user(db_session):
    """创建已认证的测试用户"""
    # 直接创建测试用户
    user = TestUser(
        id=str(uuid.uuid4()),
        email="testuser@example.com",
        hashed_password=get_password_hash("testpassword123"),
        full_name="测试用户",
        is_active=True,
        is_verified=True
    )
    
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    
    # 生成访问令牌
    access_token = create_access_token(
        subject=user.email
    )
    
    return user, access_token 