"""
主题管理接口集成测试
"""

import pytest
import json
from datetime import datetime

from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.themes
class TestThemesIntegration:
    """主题管理接口集成测试"""
    
    @pytest.fixture
    def theme_data(self):
        """测试主题数据"""
        return {
            "name": "测试主题",
            "description": "这是一个集成测试主题",
            "theme_data": {
                "colors": {
                    "primary": "#007bff",
                    "secondary": "#6c757d",
                    "success": "#28a745",
                    "warning": "#ffc107",
                    "danger": "#dc3545"
                },
                "fonts": {
                    "title": "Arial Black",
                    "body": "Roboto",
                    "mono": "Courier New"
                },
                "layout": {
                    "header_height": "60px",
                    "sidebar_width": "250px",
                    "border_radius": "4px"
                }
            },
            "is_public": False
        }
    
    @pytest.fixture
    def public_theme_data(self):
        """公开主题数据"""
        return {
            "name": "公开测试主题",
            "description": "这是一个公开的测试主题",
            "theme_data": {
                "colors": {
                    "primary": "#28a745",
                    "secondary": "#17a2b8"
                },
                "fonts": {
                    "title": "Georgia",
                    "body": "Times New Roman"
                }
            },
            "is_public": True
        }
    
    def test_create_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功创建主题"""
        # 设置认证
        client.set_auth_token(authenticated_user["token"])
        
        # 创建主题
        response = client.post("/themes", json=theme_data)
        
        # 验证响应
        assert response.status_code == 201
        
        theme = response.json()
        assert theme["name"] == theme_data["name"]
        assert theme["description"] == theme_data["description"]
        assert theme["theme_data"]["colors"]["primary"] == theme_data["theme_data"]["colors"]["primary"]
        assert theme["is_public"] == False
        assert theme["user_id"] == authenticated_user["user"]["id"]
        assert "id" in theme
        assert "created_at" in theme
        assert "updated_at" in theme
    
    def test_create_theme_without_auth(self, client: HTTPTestClient, theme_data):
        """测试未认证创建主题"""
        response = client.post("/themes", json=theme_data)
        assert response.status_code == 401
    
    def test_create_theme_invalid_data(self, client: HTTPTestClient, authenticated_user):
        """测试无效数据创建主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 缺少必填字段
        invalid_data = {
            "description": "缺少名称的主题"
        }
        
        response = client.post("/themes", json=invalid_data)
        assert response.status_code == 422
    
    def test_get_theme_by_id_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功获取主题详情"""
        client.set_auth_token(authenticated_user["token"])
        
        # 先创建主题
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 获取主题详情
        response = client.get(f"/themes/{theme_id}")
        
        # 验证响应
        assert response.status_code == 200
        theme = response.json()
        assert theme["id"] == theme_id
        assert theme["name"] == theme_data["name"]
        assert theme["theme_data"]["colors"]["primary"] == theme_data["theme_data"]["colors"]["primary"]
    
    def test_get_theme_by_id_not_found(self, client: HTTPTestClient, authenticated_user):
        """测试获取不存在的主题"""
        client.set_auth_token(authenticated_user["token"])
        
        response = client.get("/themes/theme_notfound")
        assert response.status_code == 404
    
    def test_get_theme_access_denied(self, client: HTTPTestClient, multiple_users, theme_data):
        """测试访问其他用户的私有主题被拒绝"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建私有主题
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
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2登录并尝试访问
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
        response = client.get(f"/themes/{theme_id}")
        assert response.status_code == 403
    
    def test_get_public_theme_access_allowed(self, client: HTTPTestClient, multiple_users, public_theme_data):
        """测试访问公开主题允许"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1创建公开主题
        client.set_auth_token(user1["token"])
        create_response = client.post("/themes", json=public_theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2访问公开主题
        client.set_auth_token(user2["token"])
        response = client.get(f"/themes/{theme_id}")
        assert response.status_code == 200
        
        theme = response.json()
        assert theme["id"] == theme_id
        assert theme["is_public"] == True
    
    def test_update_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功更新主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建主题
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 更新数据
        update_data = {
            "name": "更新后的主题名称",
            "description": "更新后的描述",
            "is_public": True
        }
        
        # 更新主题
        response = client.put(f"/themes/{theme_id}", json=update_data)
        
        # 验证响应
        assert response.status_code == 200
        updated_theme = response.json()
        assert updated_theme["name"] == update_data["name"]
        assert updated_theme["description"] == update_data["description"]
        assert updated_theme["is_public"] == True
        assert updated_theme["theme_data"]["colors"]["primary"] == theme_data["theme_data"]["colors"]["primary"]  # 保留原有数据
    
    def test_update_theme_permission_denied(self, client: HTTPTestClient, multiple_users, theme_data):
        """测试更新其他用户主题被拒绝"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1创建主题
        client.set_auth_token(user1["token"])
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2尝试更新
        client.set_auth_token(user2["token"])
        update_data = {"name": "恶意更新"}
        response = client.put(f"/themes/{theme_id}", json=update_data)
        assert response.status_code == 403
    
    def test_delete_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功删除主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建主题
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 删除主题
        response = client.delete(f"/themes/{theme_id}")
        assert response.status_code == 200
        
        # 验证删除后无法获取
        get_response = client.get(f"/themes/{theme_id}")
        assert get_response.status_code == 404
    
    def test_delete_theme_permission_denied(self, client: HTTPTestClient, multiple_users, theme_data):
        """测试删除其他用户主题被拒绝"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1创建主题
        client.set_auth_token(user1["token"])
        create_response = client.post("/themes", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2尝试删除
        client.set_auth_token(user2["token"])
        response = client.delete(f"/themes/{theme_id}")
        assert response.status_code == 403
    
    def test_get_user_themes_success(self, client: HTTPTestClient, authenticated_user, theme_data, public_theme_data):
        """测试获取用户主题列表"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建多个主题
        theme_ids = []
        for data in [theme_data, public_theme_data]:
            create_response = client.post("/themes", json=data)
            assert create_response.status_code == 201
            theme_ids.append(create_response.json()["id"])
        
        # 获取用户主题列表
        response = client.get("/themes/me")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert "themes" in data
        assert "total" in data
        assert data["total"] >= 2
        
        # 验证所有主题都属于当前用户
        for theme in data["themes"]:
            assert theme["user_id"] == authenticated_user["user"]["id"]
            assert theme["id"] in theme_ids
    
    def test_get_user_themes_pagination(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试用户主题列表分页"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建多个主题
        for i in range(5):
            data = theme_data.copy()
            data["name"] = f"主题{i}"
            create_response = client.post("/themes", json=data)
            assert create_response.status_code == 201
        
        # 分页查询
        response = client.get("/themes/me?skip=2&limit=2")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert len(data["themes"]) == 2
        assert data["total"] >= 5
    
    def test_get_public_themes_success(self, client: HTTPTestClient, multiple_users, public_theme_data):
        """测试获取公开主题列表"""
        # 多个用户创建公开主题
        theme_ids = []
        for user in multiple_users[:2]:
            client.set_auth_token(user["token"])
            data = public_theme_data.copy()
            data["name"] = f"用户{user['user']['email']}的公开主题"
            
            create_response = client.post("/themes", json=data)
            assert create_response.status_code == 201
            theme_ids.append(create_response.json()["id"])
        
        # 获取公开主题列表（任意用户都可以访问）
        client.set_auth_token(multiple_users[0]["token"])
        response = client.get("/themes/public")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert "themes" in data
        assert "total" in data
        
        # 验证所有主题都是公开的
        for theme in data["themes"]:
            assert theme["is_public"] == True
    
    def test_get_all_themes_success(self, client: HTTPTestClient, authenticated_user, theme_data, public_theme_data):
        """测试获取用户可访问的所有主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建私有主题
        private_response = client.post("/themes", json=theme_data)
        assert private_response.status_code == 201
        
        # 创建公开主题
        public_response = client.post("/themes", json=public_theme_data)
        assert public_response.status_code == 201
        
        # 获取所有可访问的主题
        response = client.get("/themes")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert "themes" in data
        assert "total" in data
        
        # 验证包含用户自己的主题和公开主题
        user_themes = [t for t in data["themes"] if t["user_id"] == authenticated_user["user"]["id"]]
        public_themes = [t for t in data["themes"] if t["is_public"] and t["user_id"] != authenticated_user["user"]["id"]]
        
        assert len(user_themes) >= 2  # 至少包含我们创建的两个主题
    
    def test_theme_data_structure_validation(self, client: HTTPTestClient, authenticated_user):
        """测试主题数据结构验证"""
        client.set_auth_token(authenticated_user["token"])
        
        # 测试复杂的主题数据结构
        complex_theme_data = {
            "name": "复杂主题",
            "description": "包含复杂数据结构的主题",
            "theme_data": {
                "colors": {
                    "primary": "#007bff",
                    "palette": ["#ff0000", "#00ff00", "#0000ff"]
                },
                "typography": {
                    "font_sizes": {
                        "h1": "2.5rem",
                        "h2": "2rem",
                        "body": "1rem"
                    },
                    "line_heights": {
                        "tight": 1.2,
                        "normal": 1.5,
                        "loose": 1.8
                    }
                },
                "components": {
                    "button": {
                        "padding": "8px 16px",
                        "border_radius": "4px",
                        "variants": {
                            "primary": {"bg": "#007bff", "color": "#ffffff"},
                            "secondary": {"bg": "#6c757d", "color": "#ffffff"}
                        }
                    }
                }
            },
            "is_public": False
        }
        
        response = client.post("/themes", json=complex_theme_data)
        
        # 验证复杂数据结构能正确保存和返回
        assert response.status_code == 201
        theme = response.json()
        assert theme["theme_data"]["colors"]["palette"] == ["#ff0000", "#00ff00", "#0000ff"]
        assert theme["theme_data"]["typography"]["font_sizes"]["h1"] == "2.5rem"
        assert theme["theme_data"]["components"]["button"]["variants"]["primary"]["bg"] == "#007bff"
    
    def test_theme_search_and_filter(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试主题搜索和过滤功能"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建不同类型的主题
        themes_data = [
            {"name": "商务主题", "description": "适用于商务演示", "theme_data": {"type": "business"}, "is_public": True},
            {"name": "创意主题", "description": "适用于创意展示", "theme_data": {"type": "creative"}, "is_public": False},
            {"name": "简约主题", "description": "简约风格设计", "theme_data": {"type": "minimal"}, "is_public": True}
        ]
        
        for data in themes_data:
            create_response = client.post("/themes", json=data)
            assert create_response.status_code == 201
        
        # 测试按名称搜索
        search_response = client.get("/themes?search=商务")
        assert search_response.status_code == 200
        search_data = search_response.json()
        business_themes = [t for t in search_data["themes"] if "商务" in t["name"]]
        assert len(business_themes) >= 1
        
        # 测试只获取公开主题
        public_response = client.get("/themes/public")
        assert public_response.status_code == 200
        public_data = public_response.json()
        public_themes = [t for t in public_data["themes"] if t["is_public"]]
        assert len(public_themes) >= 2  # 至少有商务主题和简约主题 