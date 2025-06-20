"""
认证功能集成测试
通过真实HTTP请求测试用户注册、登录、令牌验证等完整流程
"""

import pytest
import uuid
from typing import Dict, Any

from tests.conftest import TestClient


@pytest.mark.integration
@pytest.mark.auth
class TestAuthIntegration:
    """认证功能集成测试类"""

    def test_user_registration_flow(self, client: TestClient, db_session):
        """测试用户注册完整流程"""
        # 准备测试数据
        user_data = {
            "email": f"newuser-{uuid.uuid4().hex[:8]}@example.com",
            "password": "securepassword123",
            "full_name": "新注册用户"
        }
        
        # 1. 发送注册请求
        response = client.post("/auth/register", json=user_data)
        
        # 2. 验证注册响应
        assert response.status_code == 201, f"注册失败: {response.text}"
        
        user_info = response.json()
        assert user_info["email"] == user_data["email"]
        assert user_info["full_name"] == user_data["full_name"]
        assert user_info["is_active"] is True
        assert "id" in user_info
        assert "created_at" in user_info
        assert "updated_at" in user_info
        assert "preferences" in user_info
        # 确保敏感信息不会返回
        assert "hashed_password" not in user_info
        assert "password" not in user_info
        
        # 3. 验证用户已存储到数据库
        from app.models.user import User
        db_user = db_session.query(User).filter(User.email == user_data["email"]).first()
        assert db_user is not None
        assert db_user.email == user_data["email"]
        assert db_user.full_name == user_data["full_name"]
        assert db_user.is_active is True
        
        # 4. 验证密码已正确哈希
        from app.core.security import verify_password
        assert verify_password(user_data["password"], db_user.hashed_password)

    def test_duplicate_email_registration(self, client: TestClient, registered_user: Dict[str, Any]):
        """测试重复邮箱注册被拒绝"""
        # 尝试用已存在的邮箱再次注册
        duplicate_user_data = {
            "email": registered_user["email"],
            "password": "differentpassword123",
            "full_name": "重复邮箱用户"
        }
        
        response = client.post("/auth/register", json=duplicate_user_data)
        
        # 验证返回400错误
        assert response.status_code == 400
        error_detail = response.json()["detail"]
        assert "邮箱" in error_detail or "email" in error_detail.lower()

    def test_invalid_email_registration(self, client: TestClient):
        """测试无效邮箱格式注册"""
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "user@",
            "user.example.com",
            ""
        ]
        
        for invalid_email in invalid_emails:
            user_data = {
                "email": invalid_email,
                "password": "validpassword123",
                "full_name": "测试用户"
            }
            
            response = client.post("/auth/register", json=user_data)
            assert response.status_code == 422, f"邮箱 {invalid_email} 应该被拒绝"

    def test_weak_password_registration(self, client: TestClient):
        """测试弱密码注册被拒绝"""
        weak_passwords = [
            "123",          # 太短
            "password",     # 无数字
            "12345678",     # 无字母
            "",             # 空密码
        ]
        
        for weak_password in weak_passwords:
            user_data = {
                "email": f"user-{uuid.uuid4().hex[:8]}@example.com",
                "password": weak_password,
                "full_name": "弱密码用户"
            }
            
            response = client.post("/auth/register", json=user_data)
            assert response.status_code == 422, f"密码 '{weak_password}' 应该被拒绝"

    def test_user_login_flow(self, client: TestClient, registered_user: Dict[str, Any]):
        """测试用户登录完整流程"""
        # 1. 发送登录请求
        login_data = {
            "username": registered_user["email"],
            "password": registered_user["password"]
        }
        
        response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        # 2. 验证登录响应
        assert response.status_code == 200, f"登录失败: {response.text}"
        
        token_data = response.json()
        assert "access_token" in token_data
        assert token_data["token_type"] == "bearer"
        assert len(token_data["access_token"]) > 0
        
        # 3. 使用令牌访问受保护的接口
        client.set_auth_token(token_data["access_token"])
        
        profile_response = client.get("/users/me")
        assert profile_response.status_code == 200
        
        profile_data = profile_response.json()
        assert profile_data["email"] == registered_user["email"]
        assert profile_data["full_name"] == registered_user["full_name"]

    def test_login_with_wrong_email(self, client: TestClient):
        """测试错误邮箱登录"""
        login_data = {
            "username": f"nonexistent-{uuid.uuid4().hex[:8]}@example.com",
            "password": "anypassword123"
        }
        
        response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 401
        error_detail = response.json()["detail"]
        assert "incorrect" in error_detail.lower() or "错误" in error_detail

    def test_login_with_wrong_password(self, client: TestClient, registered_user: Dict[str, Any]):
        """测试错误密码登录"""
        login_data = {
            "username": registered_user["email"],
            "password": "wrongpassword123"
        }
        
        response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 401
        error_detail = response.json()["detail"]
        assert "incorrect" in error_detail.lower() or "错误" in error_detail

    def test_login_inactive_user(self, client: TestClient, db_session):
        """测试未激活用户登录"""
        # 1. 直接在数据库中创建未激活用户
        from app.models.user import User
        from app.core.security import get_password_hash
        
        inactive_user = User(
            email=f"inactive-{uuid.uuid4().hex[:8]}@example.com",
            full_name="未激活用户",
            hashed_password=get_password_hash("password123"),
            is_active=False
        )
        
        db_session.add(inactive_user)
        db_session.commit()
        
        # 2. 尝试登录
        login_data = {
            "username": inactive_user.email,
            "password": "password123"
        }
        
        response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        # 3. 验证登录被拒绝
        assert response.status_code == 401
        error_detail = response.json()["detail"]
        assert "inactive" in error_detail.lower() or "未激活" in error_detail

    def test_protected_endpoint_without_token(self, client: TestClient):
        """测试未认证访问受保护接口"""
        response = client.get("/users/me")
        assert response.status_code == 401

    def test_protected_endpoint_with_invalid_token(self, client: TestClient):
        """测试无效令牌访问受保护接口"""
        client.set_auth_token("invalid_token_12345")
        
        response = client.get("/users/me")
        assert response.status_code == 401

    def test_token_expiration_handling(self, client: TestClient, registered_user: Dict[str, Any]):
        """测试令牌过期处理（模拟测试）"""
        # 注意：这是一个简化的测试，真实的令牌过期测试需要更复杂的设置
        
        # 1. 正常登录获取令牌
        login_data = {
            "username": registered_user["email"],
            "password": registered_user["password"]
        }
        
        response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        assert response.status_code == 200
        token_data = response.json()
        
        # 2. 使用有效令牌访问
        client.set_auth_token(token_data["access_token"])
        response = client.get("/users/me")
        assert response.status_code == 200
        
        # 3. 清除令牌，模拟令牌失效
        client.clear_auth_token()
        response = client.get("/users/me")
        assert response.status_code == 401

    def test_complete_auth_workflow(self, client: TestClient):
        """测试完整的认证工作流程"""
        # 1. 注册新用户
        user_data = {
            "email": f"workflow-{uuid.uuid4().hex[:8]}@example.com",
            "password": "workflowpassword123",
            "full_name": "工作流测试用户"
        }
        
        register_response = client.post("/auth/register", json=user_data)
        assert register_response.status_code == 201
        
        # 2. 登录获取令牌
        login_data = {
            "username": user_data["email"],
            "password": user_data["password"]
        }
        
        login_response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response.status_code == 200
        
        token_data = login_response.json()
        client.set_auth_token(token_data["access_token"])
        
        # 3. 访问用户信息
        profile_response = client.get("/users/me")
        assert profile_response.status_code == 200
        
        profile_data = profile_response.json()
        assert profile_data["email"] == user_data["email"]
        
        # 4. 注销（清除令牌）
        client.clear_auth_token()
        
        # 5. 验证无法再访问受保护资源
        protected_response = client.get("/users/me")
        assert protected_response.status_code == 401
        
        print("✅ 完整认证工作流程测试通过") 