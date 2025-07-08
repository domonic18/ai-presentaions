"""
主题管理接口集成测试
"""

import pytest
from typing import Dict, Any
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.themes
class TestThemesIntegration:
    """主题管理接口集成测试类"""
    
    @pytest.fixture
    def theme_data(self):
        """测试主题数据"""
        return {
            "name": "测试主题",
            "description": "这是一个测试主题",
            "theme_data": {
                "colors": {
                    "primary": "#3B82F6",
                    "secondary": "#64748B",
                    "background": "#F8FAFC",
                    "text": "#1E293B"
                },
                "typography": {
                    "font_family": "Inter",
                    "font_sizes": {
                        "title": "2rem",
                        "subtitle": "1.5rem",
                        "body": "1rem"
                    }
                },
                "layout": {
                    "spacing": "1rem",
                    "border_radius": "0.5rem"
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
                    "primary": "#7C3AED",
                    "secondary": "#A855F7"
                }
            },
            "is_public": True
        }
    
    def test_create_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功创建主题"""
        client.set_auth_token(authenticated_user["token"])
        
        response = client.post("/themes/custom", json=theme_data)
        
        # 验证响应
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == theme_data["name"]
        assert data["description"] == theme_data["description"]
        assert data["is_public"] == theme_data["is_public"]
        assert data["theme_data"]["colors"]["primary"] == theme_data["theme_data"]["colors"]["primary"]
        assert "id" in data
        assert "created_at" in data

    def test_create_theme_without_auth(self, client: HTTPTestClient, theme_data):
        """测试未认证创建主题被拒绝"""
        response = client.post("/themes/custom", json=theme_data)
        assert response.status_code == 403

    def test_create_theme_invalid_data(self, client: HTTPTestClient, authenticated_user):
        """测试无效数据创建主题失败"""
        client.set_auth_token(authenticated_user["token"])
        
        invalid_data = {"name": ""}  # 缺少必要字段
        response = client.post("/themes/custom", json=invalid_data)
        assert response.status_code == 422

    def test_get_theme_by_id_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功获取主题详情"""
        client.set_auth_token(authenticated_user["token"])
        
        # 先创建主题
        create_response = client.post("/themes/custom", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 获取主题详情
        response = client.get(f"/themes/custom/{theme_id}")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == theme_id
        assert data["name"] == theme_data["name"]

    def test_get_theme_by_id_not_found(self, client: HTTPTestClient, authenticated_user):
        """测试获取不存在的主题"""
        client.set_auth_token(authenticated_user["token"])
        
        response = client.get("/themes/custom/nonexistent-id")
        assert response.status_code == 404  # 不存在的主题应该返回404
        data = response.json()
        assert "detail" in data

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
        create_response = client.post("/themes/custom", json=theme_data)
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
        response = client.get(f"/themes/custom/{theme_id}")
        assert response.status_code == 403  # 无权限访问应该返回403
        data = response.json()
        assert "detail" in data

    def test_get_public_theme_access_allowed(self, client: HTTPTestClient, multiple_users, public_theme_data):
        """测试访问公开主题被允许"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建公开主题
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
        create_response = client.post("/themes/custom", json=public_theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2登录并访问公开主题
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
        response = client.get(f"/themes/custom/{theme_id}")
        assert response.status_code == 200

    def test_update_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功更新主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 先创建主题
        create_response = client.post("/themes/custom", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 更新主题
        update_data = {
            "name": "更新后的主题名称",
            "description": "更新后的主题描述"
        }
        response = client.put(f"/themes/custom/{theme_id}", json=update_data)
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
        assert data["description"] == update_data["description"]

    def test_update_theme_permission_denied(self, client: HTTPTestClient, multiple_users, theme_data):
        """测试更新其他用户主题被拒绝"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建主题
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
        create_response = client.post("/themes/custom", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2登录并尝试更新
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
        update_data = {"name": "恶意更新"}
        response = client.put(f"/themes/custom/{theme_id}", json=update_data)
        assert response.status_code == 403

    def test_delete_theme_success(self, client: HTTPTestClient, authenticated_user, theme_data):
        """测试成功删除主题"""
        client.set_auth_token(authenticated_user["token"])
        
        # 先创建主题
        create_response = client.post("/themes/custom", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 删除主题
        response = client.delete(f"/themes/custom/{theme_id}")
        assert response.status_code == 204
        
        # 验证删除后无法获取
        get_response = client.get(f"/themes/custom/{theme_id}")
        assert get_response.status_code == 404
        data = get_response.json()
        assert "detail" in data

    def test_delete_theme_permission_denied(self, client: HTTPTestClient, multiple_users, theme_data):
        """测试删除其他用户主题被拒绝"""
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录并创建主题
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
        create_response = client.post("/themes/custom", json=theme_data)
        assert create_response.status_code == 201
        theme_id = create_response.json()["id"]
        
        # 用户2登录并尝试删除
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
        response = client.delete(f"/themes/custom/{theme_id}")
        assert response.status_code == 403

    def test_get_user_themes_success(self, client: HTTPTestClient, authenticated_user, theme_data, public_theme_data):
        """测试获取用户主题列表"""
        client.set_auth_token(authenticated_user["token"])
        
        # 创建多个主题
        theme_ids = []
        for data in [theme_data, public_theme_data]:
            create_response = client.post("/themes/custom", json=data)
            assert create_response.status_code == 201
            theme_ids.append(create_response.json()["id"])
        
        # 获取用户主题列表
        response = client.get("/themes/custom/list")
        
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
            create_response = client.post("/themes/custom", json=data)
            assert create_response.status_code == 201
        
        # 分页查询
        response = client.get("/themes/custom/list?skip=2&limit=2")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert len(data["themes"]) <= 2  # 分页后数量应该不超过2个
        assert data["total"] >= 5

    def test_get_public_themes_success(self, client: HTTPTestClient, multiple_users, public_theme_data):
        """测试获取公开主题列表"""
        # 多个用户创建公开主题
        theme_ids = []
        for i, user in enumerate(multiple_users[:2]):
            # 用户登录
            login_data = {
                "username": user["email"],
                "password": user["password"]
            }
            login_response = client.post(
                "/auth/login",
                data=login_data,
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            assert login_response.status_code == 200
            user_token = login_response.json()["access_token"]
            
            client.set_auth_token(user_token)
            data = public_theme_data.copy()
            data["name"] = f"用户{user['email']}的公开主题"
            
            create_response = client.post("/themes/custom", json=data)
            assert create_response.status_code == 201
            theme_ids.append(create_response.json()["id"])
        
        # 获取公开主题列表（最后一个用户的token）
        response = client.get("/themes/public/list")
        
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
        private_response = client.post("/themes/custom", json=theme_data)
        assert private_response.status_code == 201
        
        # 创建公开主题
        public_response = client.post("/themes/custom", json=public_theme_data)
        assert public_response.status_code == 201
        
        # 获取所有可访问的主题（包括系统主题）
        response = client.get("/themes/custom/list?include_public=true")
        
        # 验证响应
        assert response.status_code == 200
        data = response.json()
        assert "themes" in data
        
        # 验证包含系统主题和用户主题
        assert len(data["themes"]) >= 2  # 至少包含我们创建的主题和系统主题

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
        
        response = client.post("/themes/custom", json=complex_theme_data)
        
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
            create_response = client.post("/themes/custom", json=data)
            assert create_response.status_code == 201
        
        # 获取所有主题（包含搜索功能）
        search_response = client.get("/themes/custom/list?include_public=true")
        assert search_response.status_code == 200
        search_data = search_response.json()
        
        # 验证有系统主题和自定义主题
        assert len(search_data["themes"]) >= 3  # 系统主题 + 我们创建的主题
        
        # 获取公开主题
        public_response = client.get("/themes/public/list")
        assert public_response.status_code == 200
        public_data = public_response.json()
        public_themes = [t for t in public_data["themes"] if t["is_public"]]
        assert len(public_themes) >= 2  # 至少有商务主题和简约主题 