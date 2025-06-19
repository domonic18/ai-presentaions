"""
用户接口测试
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


class TestUsers:
    """用户接口测试类"""
    
    def test_get_current_user_success(self, client: TestClient, authenticated_user):
        """测试获取当前用户信息成功"""
        user, token = authenticated_user
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/users/me", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == str(user.id)
        assert data["email"] == user.email
        assert data["full_name"] == user.full_name
        assert "password" not in data  # 确保密码不被返回
    
    def test_get_current_user_unauthorized(self, client: TestClient):
        """测试未认证时获取用户信息"""
        response = client.get("/api/v1/users/me")
        
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"]
    
    def test_get_current_user_invalid_token(self, client: TestClient):
        """测试无效token获取用户信息"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/api/v1/users/me", headers=headers)
        
        assert response.status_code == 401
        assert "无效的认证凭证" in response.json()["detail"]
    
    def test_update_user_success(self, client: TestClient, authenticated_user):
        """测试更新用户信息成功"""
        user, token = authenticated_user
        
        update_data = {
            "full_name": "更新后的姓名",
            "preferences": {
                "theme": "dark",
                "language": "zh-CN"
            }
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.put("/api/v1/users/me", json=update_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["preferences"] == update_data["preferences"]
    
    def test_update_user_partial(self, client: TestClient, authenticated_user):
        """测试部分更新用户信息"""
        user, token = authenticated_user
        
        update_data = {
            "full_name": "仅更新姓名"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.put("/api/v1/users/me", json=update_data, headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["email"] == user.email  # 邮箱保持不变
    
    def test_update_user_unauthorized(self, client: TestClient):
        """测试未认证时更新用户信息"""
        update_data = {
            "full_name": "新姓名"
        }
        
        response = client.put("/api/v1/users/me", json=update_data)
        
        assert response.status_code == 403
        assert "Not authenticated" in response.json()["detail"] 