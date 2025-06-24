"""
用户接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.users
class TestUsers:
    """用户接口集成测试类"""
    
    def test_get_current_user_success(self, authenticated_user):
        """测试获取当前用户信息成功"""
        client = authenticated_user["client"]
        user = authenticated_user["user"]
        
        response = client.get("/users/me")
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user["id"]
        assert data["email"] == user["email"]
        assert data["full_name"] == user["full_name"]
        assert "password" not in data  # 确保密码不被返回
    
    def test_get_current_user_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取用户信息"""
        response = client.get("/users/me")
        
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
        error_detail = response.json()["detail"]
        assert any(word in error_detail.lower() for word in ["not authenticated", "未认证", "unauthorized", "forbidden"])
    
    def test_get_current_user_invalid_token(self, client: HTTPTestClient):
        """测试无效token获取用户信息"""
        client.set_auth_token("invalid_token")
        response = client.get("/users/me")
        
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
        error_detail = response.json()["detail"]
        assert any(word in error_detail.lower() for word in ["invalid", "无效", "unauthorized", "token"])
    
    def test_update_user_success(self, authenticated_user):
        """测试更新用户信息成功"""
        client = authenticated_user["client"]
        
        update_data = {
            "full_name": "更新后的姓名",
            "preferences": {
                "theme": "dark",
                "language": "zh-CN"
            }
        }
        
        response = client.put("/users/me", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["preferences"] == update_data["preferences"]
    
    def test_update_user_partial(self, authenticated_user):
        """测试部分更新用户信息"""
        client = authenticated_user["client"]
        user = authenticated_user["user"]
        
        update_data = {
            "full_name": "仅更新姓名"
        }
        
        response = client.put("/users/me", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["full_name"] == update_data["full_name"]
        assert data["email"] == user["email"]  # 邮箱保持不变
    
    def test_update_user_unauthorized(self, client: HTTPTestClient):
        """测试未认证时更新用户信息"""
        update_data = {
            "full_name": "新姓名"
        }
        
        response = client.put("/users/me", json=update_data)
        
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
        error_detail = response.json()["detail"]
        assert any(word in error_detail.lower() for word in ["not authenticated", "未认证", "unauthorized", "forbidden"]) 