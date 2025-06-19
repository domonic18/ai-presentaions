"""
认证接口测试
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.services.user import UserService


class TestAuth:
    """认证接口测试类"""
    
    def test_register_success(self, client: TestClient, db_session: Session):
        """测试用户注册成功"""
        user_data = {
            "email": "test@example.com",
            "password": "testpassword123",
            "full_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
        
        # 验证用户是否被创建
        user_service = UserService(db_session)
        user = user_service.get_by_email(user_data["email"])
        assert user is not None
        assert user.email == user_data["email"]
        assert user.full_name == user_data["full_name"]
    
    def test_register_duplicate_email(self, client: TestClient, db_session: Session):
        """测试重复邮箱注册"""
        user_data = {
            "email": "duplicate@example.com",
            "password": "testpassword123",
            "full_name": "测试用户1"
        }
        
        # 第一次注册
        response1 = client.post("/api/v1/auth/register", json=user_data)
        assert response1.status_code == 201
        
        # 第二次注册相同邮箱
        user_data["full_name"] = "测试用户2"
        response2 = client.post("/api/v1/auth/register", json=user_data)
        
        assert response2.status_code == 400
        assert "邮箱已被注册" in response2.json()["detail"]
    
    def test_register_invalid_email(self, client: TestClient):
        """测试无效邮箱格式"""
        user_data = {
            "email": "invalid-email",
            "password": "testpassword123",
            "full_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 422  # Validation error
    
    def test_login_success(self, client: TestClient, db_session: Session):
        """测试用户登录成功"""
        # 先注册用户
        user_data = {
            "email": "login@example.com",
            "password": "testpassword123",
            "full_name": "登录测试用户"
        }
        client.post("/api/v1/auth/register", json=user_data)
        
        # 登录
        login_data = {
            "email": user_data["email"],
            "password": user_data["password"]
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data
    
    def test_login_wrong_password(self, client: TestClient, db_session: Session):
        """测试错误密码登录"""
        # 先注册用户
        user_data = {
            "email": "wrongpass@example.com",
            "password": "correctpassword",
            "full_name": "密码测试用户"
        }
        client.post("/api/v1/auth/register", json=user_data)
        
        # 使用错误密码登录
        login_data = {
            "email": user_data["email"],
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "用户名或密码错误" in response.json()["detail"]
    
    def test_login_nonexistent_user(self, client: TestClient):
        """测试不存在的用户登录"""
        login_data = {
            "email": "nonexistent@example.com",
            "password": "somepassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        assert "用户名或密码错误" in response.json()["detail"] 