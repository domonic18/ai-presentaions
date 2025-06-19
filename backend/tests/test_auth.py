"""
认证功能测试
测试用户注册、登录、令牌验证等功能
"""

import pytest
import uuid
from fastapi import status
from sqlalchemy.orm import Session

from app.core.security import verify_password
from app.models.user import User
from app.schemas.user import UserCreate


@pytest.mark.auth
class TestAuth:
    """认证功能测试类"""

    def test_register_success(self, client, db_session: Session):
        """测试成功注册"""
        # 使用随机邮箱避免冲突
        random_email = f"newuser-{uuid.uuid4().hex[:8]}@example.com"
        user_data = {
            "email": random_email,
            "password": "newpassword123",
            "full_name": "新用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        
        # 验证响应数据
        assert data["email"] == user_data["email"]
        assert data["full_name"] == user_data["full_name"]
        assert data["is_active"] is True
        assert "id" in data
        assert "hashed_password" not in data  # 不应该返回密码哈希
        assert "created_at" in data
        assert "updated_at" in data
        assert "preferences" in data

    def test_register_duplicate_email(self, client, test_user):
        """测试重复邮箱注册"""
        user_data = {
            "email": test_user.email,  # 使用已存在的邮箱
            "password": "anotherpassword123",
            "full_name": "另一个用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        data = response.json()
        assert "邮箱" in data["detail"] or "email" in data["detail"].lower()

    def test_register_invalid_email(self, client):
        """测试无效邮箱格式"""
        user_data = {
            "email": "invalid-email",
            "password": "password123",
            "full_name": "测试用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_register_weak_password(self, client):
        """测试弱密码"""
        random_email = f"weakpass-{uuid.uuid4().hex[:8]}@example.com"
        user_data = {
            "email": random_email,
            "password": "123",  # 太短的密码
            "full_name": "弱密码用户"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_login_success(self, client, test_user):
        """测试成功登录"""
        login_data = {
            "username": test_user.email,  # OAuth2使用username字段
            "password": "testpassword123"
        }
        
        response = client.post(
            "/api/v1/auth/login",
            data=login_data,  # OAuth2使用form data
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        # 验证响应包含访问令牌
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["access_token"] is not None
        assert len(data["access_token"]) > 0

    def test_login_wrong_email(self, client):
        """测试错误邮箱登录"""
        random_email = f"nonexistent-{uuid.uuid4().hex[:8]}@example.com"
        login_data = {
            "username": random_email,
            "password": "password123"
        }
        
        response = client.post(
            "/api/v1/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "incorrect" in data["detail"].lower() or "错误" in data["detail"]

    def test_login_wrong_password(self, client, db_session: Session):
        """测试错误密码登录"""
        # 创建专门用于密码测试的用户
        from app.core.security import get_password_hash
        
        random_email = f"wrongpass-{uuid.uuid4().hex[:8]}@example.com"
        test_user = User(
            email=random_email,
            full_name="密码测试用户",
            hashed_password=get_password_hash("correctpassword123"),
            is_active=True
        )
        db_session.add(test_user)
        db_session.commit()
        
        login_data = {
            "username": test_user.email,
            "password": "wrongpassword123"  # 错误密码
        }
        
        response = client.post(
            "/api/v1/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "incorrect" in data["detail"].lower() or "错误" in data["detail"]

    def test_login_inactive_user(self, client, db_session: Session):
        """测试禁用用户登录"""
        from app.core.security import get_password_hash
        
        # 创建未激活的用户
        random_email = f"inactive-{uuid.uuid4().hex[:8]}@example.com"
        inactive_user = User(
            email=random_email,
            full_name="未激活用户",
            hashed_password=get_password_hash("password123"),
            is_active=False  # 设置为未激活
        )
        db_session.add(inactive_user)
        db_session.commit()
        
        login_data = {
            "username": inactive_user.email,
            "password": "password123"
        }
        
        response = client.post(
            "/api/v1/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        data = response.json()
        assert "inactive" in data["detail"].lower() or "未激活" in data["detail"]

    def test_get_current_user_success(self, client, auth_headers):
        """测试获取当前用户信息成功"""
        response = client.get("/api/v1/users/me", headers=auth_headers)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        assert data["email"] == "testuser@example.com"
        assert data["full_name"] == "测试用户"
        assert data["is_active"] is True
        assert "id" in data
        assert "hashed_password" not in data

    def test_get_current_user_unauthorized(self, client):
        """测试未认证用户访问需要认证的接口"""
        response = client.get("/api/v1/users/me")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_get_current_user_invalid_token(self, client):
        """测试无效令牌访问"""
        headers = {"Authorization": "Bearer invalid_token_here"}
        response = client.get("/api/v1/users/me", headers=headers)
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED 