"""
收藏管理接口集成测试
"""

import pytest
import json
from datetime import datetime
from httpx import AsyncClient

from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.favorites
class TestFavoritesIntegration:
    """收藏管理接口集成测试"""
    
    @pytest.fixture
    def document_data(self):
        """测试文档数据"""
        return {
            "title": "可收藏的测试文档",
            "type": "PRESENTATION",
            "document_type": "presentation",
            "is_public": True
        }
    
    @pytest.fixture
    def private_document_data(self):
        """私有文档数据"""
        return {
            "title": "私有测试文档",
            "type": "DOCUMENT", 
            "document_type": "document",
            "is_public": False
        }
    
    def test_add_favorite_success(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试成功添加收藏"""
        # 1. 创建公开文档
        doc_response = client.post("/documents/", json=document_data)
        assert doc_response.status_code == 201
        document_id = doc_response.json()["id"]
        
        # 2. 添加收藏
        favorite_response = client.post(f"/documents/{document_id}/favorite")
        
        # 3. 验证响应
        assert favorite_response.status_code == 201
        favorite = favorite_response.json()
        assert "message" in favorite
        assert "favorite_id" in favorite
        assert favorite["message"] == "收藏成功"
    
    def test_add_favorite_document_not_found(self, client: HTTPTestClient, authenticated_user):
        """测试收藏不存在的文档"""
        # 使用不存在的文档ID
        non_existent_id = "doc_nonexistent"
        
        response = client.post(f"/documents/{non_existent_id}/favorite")
        
        assert response.status_code == 404
        assert "不存在" in response.json()["detail"]
    
    def test_add_favorite_private_document_access_denied(self, client: HTTPTestClient, multiple_users, private_document_data):
        """测试收藏无权访问的私有文档"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建私有文档
        login_data1 = {
            "username": user1["email"],
            "password": user1["password"]
        }
        login_response1 = client.post(
            "/auth/login",
            data=login_data1,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response1.status_code == 200
        user1_token = login_response1.json()["access_token"]
        
        client.set_auth_token(user1_token)
        doc_response = client.post("/documents/", json=private_document_data)
        assert doc_response.status_code == 201
        document_id = doc_response.json()["id"]
        
        # 用户2登录并尝试收藏该私有文档
        login_data2 = {
            "username": user2["email"],
            "password": user2["password"]
        }
        login_response2 = client.post(
            "/auth/login",
            data=login_data2,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response2.status_code == 200
        user2_token = login_response2.json()["access_token"]
        
        client.set_auth_token(user2_token)
        response = client.post(f"/documents/{document_id}/favorite")
        
        assert response.status_code == 403
        assert "无权收藏" in response.json()["detail"]
    
    def test_add_favorite_duplicate(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试重复收藏处理"""
        # 1. 创建文档
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        # 2. 第一次收藏
        response1 = client.post(f"/documents/{document_id}/favorite")
        assert response1.status_code == 201
        
        # 3. 第二次收藏（应该仍然成功，但返回相同收藏记录）
        response2 = client.post(f"/documents/{document_id}/favorite")
        assert response2.status_code == 201
    
    def test_remove_favorite_success(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试成功移除收藏"""
        # 1. 创建文档并添加收藏
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        client.post(f"/documents/{document_id}/favorite")
        
        # 2. 移除收藏
        response = client.delete(f"/documents/{document_id}/favorite")
        assert response.status_code == 204
    
    def test_remove_favorite_not_found(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试移除不存在的收藏"""
        # 1. 创建文档（但不收藏）
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        # 2. 尝试移除不存在的收藏
        response = client.delete(f"/documents/{document_id}/favorite")
        assert response.status_code == 404
        assert "不存在" in response.json()["detail"]
    
    def test_check_favorite_status_true(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试检查收藏状态 - 已收藏"""
        # 1. 创建文档并收藏
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        client.post(f"/documents/{document_id}/favorite")
        
        # 2. 检查收藏状态
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.status_code == 200
        assert response.json()["is_favorited"] == True
    
    def test_check_favorite_status_false(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试检查收藏状态 - 未收藏"""
        # 1. 创建文档（但不收藏）
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        # 2. 检查收藏状态
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.status_code == 200
        assert response.json()["is_favorited"] == False
    
    def test_get_favorite_documents_success(self, client: HTTPTestClient, authenticated_user):
        """测试获取收藏文档列表"""
        # 1. 创建并收藏多个文档
        document_ids = []
        for i in range(3):
            doc_data = {
                "title": f"收藏文档-{i}",
                "type": "DOCUMENT",
                "document_type": "document",
                "is_public": True
            }
            doc_response = client.post("/documents/", json=doc_data)
            document_id = doc_response.json()["id"]
            document_ids.append(document_id)
            
            # 收藏文档
            client.post(f"/documents/{document_id}/favorite")
        
        # 2. 获取收藏列表
        response = client.get("/documents/favorites/list")
        assert response.status_code == 200
        
        # 3. 验证响应
        favorites = response.json()
        assert len(favorites) >= 3
        
        # 验证返回的是文档信息
        for favorite_doc in favorites:
            assert "id" in favorite_doc
            assert "title" in favorite_doc
            assert "type" in favorite_doc
    
    def test_get_favorite_documents_pagination(self, client: HTTPTestClient, authenticated_user):
        """测试收藏文档列表分页"""
        # 1. 创建并收藏5个文档
        document_ids = []
        for i in range(5):
            doc_data = {
                "title": f"分页测试文档-{i}",
                "type": "DOCUMENT",
                "document_type": "document",
                "is_public": True
            }
            doc_response = client.post("/documents/", json=doc_data)
            document_id = doc_response.json()["id"]
            document_ids.append(document_id)
            
            client.post(f"/documents/{document_id}/favorite")
        
        # 2. 测试分页参数
        response = client.get("/documents/favorites/list?skip=0&limit=2")
        assert response.status_code == 200
        
        favorites = response.json()
        assert len(favorites) == 2
    
    def test_get_favorite_documents_empty(self, client: HTTPTestClient, authenticated_user):
        """测试获取空收藏列表"""
        response = client.get("/documents/favorites/list")
        assert response.status_code == 200
        
        favorites = response.json()
        assert isinstance(favorites, list)
        # 可能为空或包含之前测试创建的收藏
    
    def test_favorite_cross_user_isolation(self, client: HTTPTestClient, multiple_users, document_data):
        """测试用户间收藏隔离"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录、创建并收藏文档
        login_data1 = {
            "username": user1["email"],
            "password": user1["password"]
        }
        login_response1 = client.post(
            "/auth/login",
            data=login_data1,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response1.status_code == 200
        user1_token = login_response1.json()["access_token"]
        
        client.set_auth_token(user1_token)
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        client.post(f"/documents/{document_id}/favorite")
        
        # 验证用户1可以看到收藏状态
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.json()["is_favorited"] == True
        
        # 用户2登录并查看同一文档的收藏状态（应该是未收藏）
        login_data2 = {
            "username": user2["email"],
            "password": user2["password"]
        }
        login_response2 = client.post(
            "/auth/login",
            data=login_data2,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response2.status_code == 200
        user2_token = login_response2.json()["access_token"]
        
        client.set_auth_token(user2_token)
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.json()["is_favorited"] == False
    
    def test_favorite_workflow_complete(self, client: HTTPTestClient, authenticated_user, document_data):
        """测试完整的收藏工作流程"""
        # 1. 创建文档
        doc_response = client.post("/documents/", json=document_data)
        document_id = doc_response.json()["id"]
        
        # 2. 验证初始状态未收藏
        status_response = client.get(f"/documents/{document_id}/favorite/status")
        assert status_response.json()["is_favorited"] == False
        
        # 3. 添加收藏
        add_response = client.post(f"/documents/{document_id}/favorite")
        assert add_response.status_code == 201
        
        # 4. 验证已收藏状态
        status_response = client.get(f"/documents/{document_id}/favorite/status")
        assert status_response.json()["is_favorited"] == True
        
        # 5. 验证收藏列表中包含该文档
        list_response = client.get("/documents/favorites/list")
        favorites = list_response.json()
        favorite_ids = [doc["id"] for doc in favorites]
        assert document_id in favorite_ids
        
        # 6. 移除收藏
        remove_response = client.delete(f"/documents/{document_id}/favorite")
        assert remove_response.status_code == 204
        
        # 7. 验证已移除收藏状态
        status_response = client.get(f"/documents/{document_id}/favorite/status")
        assert status_response.json()["is_favorited"] == False
    
    def test_favorite_unauthorized_access(self, client: HTTPTestClient):
        """测试未认证用户访问收藏功能"""
        # 移除认证token
        client.set_auth_token(None)
        
        document_id = "any_document_id"
        
        # 尝试各种收藏操作
        responses = [
            client.post(f"/documents/{document_id}/favorite"),
            client.delete(f"/documents/{document_id}/favorite"),
            client.get(f"/documents/{document_id}/favorite/status"),
            client.get("/documents/favorites/list")
        ]
        
        for response in responses:
            assert response.status_code == 401
    
    def test_favorite_invalid_document_id_format(self, client: HTTPTestClient, authenticated_user):
        """测试无效文档ID格式处理"""
        invalid_document_ids = ["", "invalid-id", "123", "doc_"]
        
        for invalid_id in invalid_document_ids:
            # 根据路由验证，可能返回422（验证错误）或404（不存在）
            response = client.post(f"/documents/{invalid_id}/favorite")
            assert response.status_code in [404, 422] 