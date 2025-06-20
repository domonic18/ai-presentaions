"""
幻灯片管理接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.presentations
class TestPresentations:
    """幻灯片接口集成测试类"""
    
    def test_get_presentations_success(self, authenticated_user):
        """测试获取用户幻灯片列表成功"""
        client = authenticated_user["client"]
        
        response = client.get("/presentations")
        
        assert response.status_code == 200
        data = response.json()
        assert "presentations" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
        assert isinstance(data["presentations"], list)
    
    def test_get_presentations_with_pagination(self, authenticated_user):
        """测试幻灯片列表分页"""
        client = authenticated_user["client"]
        
        # 通过API创建多个幻灯片
        for i in range(5):
            presentation_data = {
                "title": f"测试幻灯片 {i+1}",
                "description": f"描述 {i+1}"
            }
            create_response = client.post("/presentations", json=presentation_data)
            assert create_response.status_code == 201
        
        # 测试分页
        response = client.get("/presentations?page=1&size=3")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["size"] == 3
        assert len(data["presentations"]) == 3
    
    def test_get_presentations_with_search(self, authenticated_user):
        """测试幻灯片列表搜索"""
        client = authenticated_user["client"]
        
        # 通过API创建测试幻灯片
        react_data = {
            "title": "React教程",
            "description": "前端开发教程"
        }
        python_data = {
            "title": "Python基础",
            "description": "后端开发教程"
        }
        
        react_response = client.post("/presentations", json=react_data)
        python_response = client.post("/presentations", json=python_data)
        
        assert react_response.status_code == 201
        assert python_response.status_code == 201
        
        # 测试搜索
        response = client.get("/presentations?search=React")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["presentations"][0]["title"] == "React教程"
    
    def test_get_presentations_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取幻灯片列表"""
        response = client.get("/presentations")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]
    
    def test_create_presentation_success(self, authenticated_user):
        """测试创建幻灯片成功"""
        client = authenticated_user["client"]
        user = authenticated_user["user"]
        
        presentation_data = {
            "title": "我的第一个幻灯片",
            "description": "这是一个测试幻灯片",
            "theme_id": "professional"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()

        # 验证响应数据
        assert data["title"] == presentation_data["title"]
        assert data["description"] == presentation_data["description"]
        assert data["theme_id"] == presentation_data["theme_id"]
        assert "id" in data
        assert data["user_id"] == user["id"]
    
    def test_create_presentation_minimal(self, authenticated_user):
        """测试最小参数创建幻灯片"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "简单幻灯片"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == presentation_data["title"]
        assert data["description"] == ""
        assert data["theme_id"] is None
    
    def test_create_presentation_with_theme(self, authenticated_user):
        """测试指定主题创建幻灯片"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "商务幻灯片",
            "description": "商务展示用",
            "theme_id": "business-pro"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["theme_id"] == "business-pro"
    
    def test_create_presentation_invalid_title(self, authenticated_user):
        """测试无效标题创建幻灯片"""
        client = authenticated_user["client"]
        
        # 测试缺少必需的title字段
        presentation_data = {
            "description": "测试描述"
            # title字段缺失
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 422  # 验证错误
    
    def test_create_presentation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建幻灯片"""
        presentation_data = {
            "title": "未授权测试",
            "description": "这应该失败"
        }
        
        response = client.post("/presentations", json=presentation_data)
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403] 