"""
基础文档管理API集成测试
"""

import uuid
import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.documents
class TestDocumentsIntegration:
    """基础文档管理集成测试类"""

    def test_create_document_success(self, client: HTTPTestClient, authenticated_user):
        """测试创建文档成功"""
        # 1. 准备文档数据
        document_data = {
            "title": f"测试文档-{uuid.uuid4().hex[:8]}",
            "type": "PRESENTATION",
            "document_type": "presentation",
            "is_public": False
        }
        
        # 2. 创建文档
        response = client.post("/documents/", json=document_data)
        assert response.status_code == 201
        
        # 3. 验证响应
        created_doc = response.json()
        assert created_doc["title"] == document_data["title"]
        assert created_doc["type"] == document_data["type"]
        assert created_doc["is_public"] == document_data["is_public"]
        assert "id" in created_doc
        assert "created_at" in created_doc

    def test_get_documents_list(self, client: HTTPTestClient, authenticated_user):
        """测试获取文档列表"""
        # 1. 先创建几个文档
        for i in range(3):
            document_data = {
                "title": f"列表测试文档-{i}",
                "type": "DOCUMENT",
                "document_type": "document",
                "is_public": False
            }
            client.post("/documents/", json=document_data)
        
        # 2. 获取文档列表
        response = client.get("/documents/")
        assert response.status_code == 200
        
        # 3. 验证响应
        result = response.json()
        assert "documents" in result
        assert "total" in result
        assert result["total"] >= 3
        assert len(result["documents"]) >= 3

    def test_get_document_by_id(self, client: HTTPTestClient, authenticated_user):
        """测试获取单个文档详情"""
        # 1. 创建文档
        document_data = {
            "title": "详情测试文档",
            "type": "NOTE",
            "document_type": "note",
            "is_public": False
        }
        
        create_response = client.post("/documents/", json=document_data)
        assert create_response.status_code == 201
        document_id = create_response.json()["id"]
        
        # 2. 获取文档详情
        response = client.get(f"/documents/{document_id}")
        assert response.status_code == 200
        
        # 3. 验证响应
        document = response.json()
        assert document["id"] == document_id
        assert document["title"] == document_data["title"]

    def test_update_document(self, client: HTTPTestClient, authenticated_user):
        """测试更新文档"""
        # 1. 创建文档
        document_data = {
            "title": "待更新文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": False
        }
        
        create_response = client.post("/documents/", json=document_data)
        assert create_response.status_code == 201
        document_id = create_response.json()["id"]
        
        # 2. 更新文档
        update_data = {
            "title": "已更新文档",
            "is_public": True
        }
        
        response = client.put(f"/documents/{document_id}", json=update_data)
        assert response.status_code == 200
        
        # 3. 验证更新结果
        updated_doc = response.json()
        assert updated_doc["title"] == update_data["title"]
        assert updated_doc["is_public"] == update_data["is_public"]

    def test_delete_document(self, client: HTTPTestClient, authenticated_user):
        """测试删除文档"""
        # 1. 创建文档
        document_data = {
            "title": "待删除文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": False
        }
        
        create_response = client.post("/documents/", json=document_data)
        assert create_response.status_code == 201
        document_id = create_response.json()["id"]
        
        # 2. 删除文档
        response = client.delete(f"/documents/{document_id}")
        assert response.status_code == 204
        
        # 3. 验证文档已删除
        get_response = client.get(f"/documents/{document_id}")
        assert get_response.status_code == 404

    def test_get_public_documents(self, client: HTTPTestClient, authenticated_user):
        """测试获取公开文档列表"""
        # 1. 创建公开文档
        document_data = {
            "title": "公开文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": True
        }
        
        client.post("/documents/", json=document_data)
        
        # 2. 获取公开文档列表（无需认证）
        # 暂时使用认证用户，实际应该测试无认证访问
        response = client.get("/documents/public/list")
        assert response.status_code == 200
        
        # 3. 验证响应
        result = response.json()
        assert "documents" in result
        assert "total" in result

    def test_document_access_control(self, client: HTTPTestClient, authenticated_user, multiple_users):
        """测试文档访问权限控制"""
        # 1. 用户A创建私有文档
        document_data = {
            "title": "私有文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": False
        }
        
        create_response = client.post("/documents/", json=document_data)
        assert create_response.status_code == 201
        document_id = create_response.json()["id"]
        
        # 2. 创建并登录用户B
        user_b = multiple_users[1]
        login_data = {
            "username": user_b["email"],
            "password": user_b["password"]
        }
        
        login_response = client.post(
            "/auth/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        assert login_response.status_code == 200
        
        user_b_token = login_response.json()["access_token"]
        client.set_auth_token(user_b_token)
        
        # 3. 用户B尝试访问用户A的私有文档，应该失败
        response = client.get(f"/documents/{document_id}")
        assert response.status_code in [403, 404]  # 取决于具体实现


@pytest.mark.integration
@pytest.mark.favorites
class TestFavoritesIntegration:
    """收藏功能集成测试类"""

    def test_add_favorite_success(self, client: HTTPTestClient, authenticated_user):
        """测试添加收藏成功"""
        # 1. 创建公开文档
        document_data = {
            "title": "待收藏文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": True
        }
        
        create_response = client.post("/documents/", json=document_data)
        assert create_response.status_code == 201
        document_id = create_response.json()["id"]
        
        # 2. 添加收藏
        response = client.post(f"/documents/{document_id}/favorite")
        assert response.status_code == 201
        
        # 3. 验证响应
        result = response.json()
        assert "message" in result
        assert "favorite_id" in result

    def test_remove_favorite_success(self, client: HTTPTestClient, authenticated_user):
        """测试移除收藏成功"""
        # 1. 创建文档并添加收藏
        document_data = {
            "title": "待移除收藏文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": True
        }
        
        create_response = client.post("/documents/", json=document_data)
        document_id = create_response.json()["id"]
        
        client.post(f"/documents/{document_id}/favorite")
        
        # 2. 移除收藏
        response = client.delete(f"/documents/{document_id}/favorite")
        assert response.status_code == 204

    def test_check_favorite_status(self, client: HTTPTestClient, authenticated_user):
        """测试检查收藏状态"""
        # 1. 创建文档
        document_data = {
            "title": "收藏状态测试文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": True
        }
        
        create_response = client.post("/documents/", json=document_data)
        document_id = create_response.json()["id"]
        
        # 2. 检查未收藏状态
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.status_code == 200
        assert response.json()["is_favorited"] == False
        
        # 3. 添加收藏后检查状态
        client.post(f"/documents/{document_id}/favorite")
        response = client.get(f"/documents/{document_id}/favorite/status")
        assert response.status_code == 200
        assert response.json()["is_favorited"] == True

    def test_get_favorite_documents(self, client: HTTPTestClient, authenticated_user):
        """测试获取收藏文档列表"""
        # 1. 创建并收藏几个文档
        for i in range(2):
            document_data = {
                "title": f"收藏文档-{i}",
                "type": "DOCUMENT",
                "document_type": "document",
                "is_public": True
            }
            
            create_response = client.post("/documents/", json=document_data)
            document_id = create_response.json()["id"]
            client.post(f"/documents/{document_id}/favorite")
        
        # 2. 获取收藏列表
        response = client.get("/documents/favorites/list")
        assert response.status_code == 200
        
        # 3. 验证响应
        favorites = response.json()
        assert len(favorites) >= 2

    def test_duplicate_favorite_handling(self, client: HTTPTestClient, authenticated_user):
        """测试重复收藏处理"""
        # 1. 创建文档
        document_data = {
            "title": "重复收藏测试文档",
            "type": "DOCUMENT",
            "document_type": "document",
            "is_public": True
        }
        
        create_response = client.post("/documents/", json=document_data)
        document_id = create_response.json()["id"]
        
        # 2. 第一次收藏
        response1 = client.post(f"/documents/{document_id}/favorite")
        assert response1.status_code == 201
        
        # 3. 第二次收藏（应该成功或返回已存在）
        response2 = client.post(f"/documents/{document_id}/favorite")
        # 根据实现可能返回201或409，这里先假设201
        assert response2.status_code == 201 