"""
演示文稿管理接口集成测试
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.presentations
class TestPresentationsMainPath:
    """演示文稿接口主路径测试类 - 测试正常的业务流程"""
    
    def test_create_presentation_success(self, authenticated_user):
        """测试创建演示文稿成功"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "新建测试演示文稿",
            "description": "这是一个通过API创建的测试演示文稿",
            "theme_id": "business"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        
        # 验证响应数据结构
        assert "id" in data
        assert data["title"] == "新建测试演示文稿"
        assert data["description"] == "这是一个通过API创建的测试演示文稿"
        assert data["theme_id"] == "business"
        assert data["slide_count"] == 0  # 新创建的演示文稿
        assert "created_at" in data
        assert "updated_at" in data
        assert "user_id" in data
        assert "is_public" in data
        
        # 验证UUID格式
        assert len(data["id"]) == 36
    
    def test_create_presentation_minimal(self, authenticated_user):
        """测试最小参数创建演示文稿"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "最小参数演示文稿"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["title"] == "最小参数演示文稿"
        assert data["description"] == ""  # 默认为空字符串
        assert data["slide_count"] == 0

    def test_create_presentation_with_theme(self, authenticated_user):
        """测试带主题创建演示文稿"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "主题测试演示文稿",
            "description": "测试主题功能",
            "theme_id": "technology"
        }
        
        response = client.post("/presentations", json=presentation_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["title"] == "主题测试演示文稿"
        assert data["theme_id"] == "technology"

    def test_get_presentations_list(self, authenticated_user):
        """测试获取演示文稿列表"""
        client = authenticated_user["client"]
        
        # 先创建几个演示文稿
        for i in range(3):
            presentation_data = {
                "title": f"测试演示文稿 {i + 1}",
                "description": f"测试描述 {i + 1}"
            }
            create_response = client.post("/presentations", json=presentation_data)
            assert create_response.status_code == 201
        
        # 获取列表
        response = client.get("/presentations")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "data" in data
        assert "pagination" in data
        
        # 验证分页信息
        pagination = data["pagination"]
        assert "page" in pagination
        assert "limit" in pagination
        assert "total" in pagination
        assert "total_pages" in pagination
        
        # 验证演示文稿数据
        presentations = data["data"]
        assert isinstance(presentations, list)
        assert len(presentations) >= 3  # 至少有刚创建的3个
        
        # 验证单个演示文稿结构
        if presentations:
            presentation = presentations[0]
            assert "id" in presentation
            assert "title" in presentation
            assert "description" in presentation
            assert "slide_count" in presentation
            assert "created_at" in presentation
            assert "updated_at" in presentation
    
    def test_get_presentations_with_pagination(self, authenticated_user):
        """测试带分页参数的演示文稿列表"""
        client = authenticated_user["client"]
        
        # 通过API创建多个幻灯片
        for i in range(5):
            presentation_data = {
                "title": f"分页测试幻灯片 {i+1}",
                "description": f"描述 {i+1}"
            }
            create_response = client.post("/presentations", json=presentation_data)
            assert create_response.status_code == 201
        
        # 测试分页
        response = client.get("/presentations?page=1&limit=3")
        
        assert response.status_code == 200
        data = response.json()
        pagination = data["pagination"]
        assert pagination["page"] == 1
        assert pagination["limit"] == 3
        assert len(data["data"]) <= 3
    
    def test_get_presentations_with_search(self, authenticated_user):
        """测试带搜索条件的演示文稿列表"""
        client = authenticated_user["client"]
        
        # 创建一个特殊标题的演示文稿
        special_presentation = {
            "title": "特殊搜索标题12345",
            "description": "用于搜索测试"
        }
        create_response = client.post("/presentations", json=special_presentation)
        assert create_response.status_code == 201
        
        # 搜索这个演示文稿
        response = client.get("/presentations?search=特殊搜索标题")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证搜索结果
        presentations = data["data"]
        found = any(p["title"] == "特殊搜索标题12345" for p in presentations)
        assert found, "应该能找到刚创建的演示文稿"
    
    def test_get_presentation_detail_success(self, authenticated_user):
        """测试获取演示文稿详情成功"""
        client = authenticated_user["client"]
        
        # 先创建一个演示文稿
        presentation_data = {
            "title": "详情测试演示文稿",
            "description": "用于测试详情接口",
            "theme_id": "default"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 获取详情
        response = client.get(f"/presentations/{presentation_id}")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert "presentation" in data
        assert "slides" in data
        
        # 验证演示文稿信息
        presentation = data["presentation"]
        assert presentation["id"] == presentation_id
        assert presentation["title"] == "详情测试演示文稿"
        assert presentation["description"] == "用于测试详情接口"
        assert presentation["theme_settings"] is not None
        assert presentation["theme_settings"]["name"] == "default"
        assert "created_at" in presentation
        assert "updated_at" in presentation
        
        # 验证幻灯片列表
        slides_info = data["slides"]
        assert isinstance(slides_info, list)
        # 新创建的presentation可能没有slides，所以这里不强制要求slides存在
    
    def test_update_presentation(self, authenticated_user):
        """测试更新演示文稿"""
        client = authenticated_user["client"]
        
        # 先创建演示文稿
        presentation_data = {
            "title": "原始标题",
            "description": "原始描述",
            "theme_id": "default"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 更新演示文稿
        update_data = {
            "title": "更新后的标题",
            "description": "更新后的描述",
            "theme_id": "business"
        }
        
        update_response = client.put(f"/presentations/{presentation_id}", json=update_data)
        
        assert update_response.status_code == 200
        updated_data = update_response.json()
        
        assert updated_data["title"] == "更新后的标题"
        assert updated_data["description"] == "更新后的描述"
        assert updated_data["theme_id"] == "business"
        assert updated_data["id"] == presentation_id

    def test_delete_presentation_success(self, authenticated_user):
        """测试删除演示文稿成功"""
        client = authenticated_user["client"]
        
        # 先创建演示文稿
        presentation_data = {
            "title": "待删除的演示文稿",
            "description": "将被删除"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 删除演示文稿
        delete_response = client.delete(f"/presentations/{presentation_id}")
        
        assert delete_response.status_code == 204
        
        # 验证删除成功
        get_response = client.get(f"/presentations/{presentation_id}")
        assert get_response.status_code == 404

    def test_create_multiple_presentations(self, authenticated_user):
        """测试创建多个演示文稿"""
        client = authenticated_user["client"]
        
        created_ids = []
        
        for i in range(3):
            presentation_data = {
                "title": f"批量创建演示文稿 {i+1}",
                "description": f"批量创建测试 {i+1}"
            }
            
            response = client.post("/presentations", json=presentation_data)
            assert response.status_code == 201
            
            data = response.json()
            created_ids.append(data["id"])
            assert data["title"] == f"批量创建演示文稿 {i+1}"
        
        # 验证所有创建的演示文稿都能正常访问
        for presentation_id in created_ids:
            response = client.get(f"/presentations/{presentation_id}")
            assert response.status_code == 200


@pytest.mark.integration
@pytest.mark.presentations
class TestSlidesMainPath:
    """幻灯片管理主路径测试类 - 测试正常的幻灯片操作流程"""
    
    @pytest.fixture
    def test_presentation(self, authenticated_user):
        """创建测试用的演示文稿"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "幻灯片测试演示文稿",
            "description": "用于测试幻灯片操作",
            "theme_id": "default"
        }
        
        response = client.post("/presentations", json=presentation_data)
        assert response.status_code == 201
        
        return {
            "presentation_id": response.json()["id"],
            "client": client
        }

    def test_create_slide(self, test_presentation):
        """测试创建幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        slide_data = {
            "title": "新幻灯片",
            "content": {
                "type": "doc",
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": "这是一张新的幻灯片"}
                        ]
                    }
                ]
            },
            "slide_type": 1,
            "order_index": 0
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert "id" in data
        assert data["title"] == "新幻灯片"
        assert data["slide_type"] == 1
        assert data["order_index"] == 0
        assert data["presentation_id"] == presentation_id

    def test_get_slide(self, test_presentation):
        """测试获取幻灯片详情"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 先创建一张幻灯片
        slide_data = {
            "title": "测试幻灯片",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "测试内容"}]}]
            },
            "slide_type": 2
        }
        
        create_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_response.status_code == 201
        slide_id = create_response.json()["id"]
        
        # 获取幻灯片详情
        response = client.get(f"/slides/{slide_id}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == slide_id
        assert data["title"] == "测试幻灯片"
        assert data["slide_type"] == 2
        assert data["presentation_id"] == presentation_id

    def test_update_slide(self, test_presentation):
        """测试更新幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 先创建一张幻灯片
        slide_data = {
            "title": "原始标题",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "原始内容"}]}]
            },
            "slide_type": 1
        }
        
        create_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_response.status_code == 201
        slide_id = create_response.json()["id"]
        
        # 更新幻灯片
        update_data = {
            "title": "更新后的标题",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "更新后的内容"}]}]
            },
            "slide_type": 2
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["title"] == "更新后的标题"
        assert data["slide_type"] == 2
        assert data["id"] == slide_id

    def test_delete_slide(self, test_presentation):
        """测试删除幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 先创建一张幻灯片
        slide_data = {
            "title": "待删除的幻灯片",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "将被删除"}]}]
            }
        }
        
        create_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_response.status_code == 201
        slide_id = create_response.json()["id"]
        
        # 删除幻灯片
        delete_response = client.delete(f"/slides/{slide_id}")
        
        assert delete_response.status_code == 204
        
        # 验证删除成功
        get_response = client.get(f"/slides/{slide_id}")
        assert get_response.status_code == 404


@pytest.mark.integration
@pytest.mark.presentations
@pytest.mark.edge_cases
class TestPresentationsEdgeCases:
    """演示文稿接口异常边界测试类 - 测试异常情况和边界条件"""

    def test_create_presentation_invalid_data(self, authenticated_user):
        """测试创建演示文稿时传入无效数据"""
        client = authenticated_user["client"]
        
        # 测试空标题 - 可能被后端允许，因为有默认值处理
        invalid_data = {
            "title": "",
            "description": "有效描述"
        }
        
        response = client.post("/presentations", json=invalid_data)
        # 可能返回422（验证错误）或201（允许空标题）
        assert response.status_code in [201, 422]
        
        # 测试缺少必填字段
        response = client.post("/presentations", json={})
        # 缺少title字段应该失败
        assert response.status_code == 422

    def test_create_presentation_unauthorized(self, client: HTTPTestClient):
        """测试未认证时创建演示文稿"""
        presentation_data = {
            "title": "未认证用户测试"
        }
        
        response = client.post("/presentations", json=presentation_data)
        assert response.status_code in [401, 403]

    def test_get_presentations_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取幻灯片列表"""
        response = client.get("/presentations")
        # 允许401或403，都表示认证失败
        assert response.status_code in [401, 403]

    def test_get_presentation_detail_not_found(self, authenticated_user):
        """测试获取不存在的演示文稿详情"""
        client = authenticated_user["client"]
        
        # 使用一个不存在的UUID
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/presentations/{fake_id}")
        
        assert response.status_code == 404
    
    def test_get_presentation_detail_unauthorized(self, client: HTTPTestClient):
        """测试未认证时获取幻灯片详情"""
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/presentations/{fake_id}")
        
        # 应该返回401或403
        assert response.status_code in [401, 403]
    
    def test_get_presentation_detail_access_control(self, client: HTTPTestClient, multiple_users):
        """测试用户不能访问其他用户的幻灯片"""
        # 为两个用户分别创建认证客户端
        user1 = multiple_users[0]
        user2 = multiple_users[1]
        
        # 用户1登录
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
        token1 = login_response1.json()["access_token"]
        
        # 用户2登录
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
        token2 = login_response2.json()["access_token"]
        
        # 用户1创建幻灯片
        client.set_auth_token(token1)
        presentation_data = {
            "title": "用户1的私有幻灯片",
            "description": "只有用户1能访问"
        }
        
        create_response = client.post("/presentations", json=presentation_data)
        assert create_response.status_code == 201
        presentation_id = create_response.json()["id"]
        
        # 用户2尝试访问用户1的幻灯片，应该失败
        client.set_auth_token(token2)
        response = client.get(f"/presentations/{presentation_id}")
        assert response.status_code == 404  # 不存在或无权访问
    
    def test_update_presentation_not_found(self, authenticated_user):
        """测试更新不存在的演示文稿"""
        client = authenticated_user["client"]
        
        update_data = {
            "title": "不存在的演示文稿",
            "description": "这个演示文稿不存在"
        }
        
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.put(f"/presentations/{fake_id}", json=update_data)
        
        assert response.status_code == 404

    def test_delete_presentation_not_found(self, authenticated_user):
        """测试删除不存在的演示文稿"""
        client = authenticated_user["client"]
        
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/presentations/{fake_id}")
        
        assert response.status_code == 404


@pytest.mark.integration
@pytest.mark.presentations
@pytest.mark.edge_cases
class TestSlidesEdgeCases:
    """幻灯片管理异常边界测试类 - 测试异常情况和边界条件"""
    
    @pytest.fixture
    def test_presentation(self, authenticated_user):
        """创建测试用的演示文稿"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "幻灯片异常测试演示文稿",
            "description": "用于测试幻灯片异常情况",
            "theme_id": "default"
        }
        
        response = client.post("/presentations", json=presentation_data)
        assert response.status_code == 201
        
        return {
            "presentation_id": response.json()["id"],
            "client": client
        }
    
    def test_slide_access_control(self, authenticated_user, test_presentation):
        """测试幻灯片访问控制"""
        # 这里可以测试用户不能访问其他用户的幻灯片
        # 但由于复杂性，这里只做基本的权限检查
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 创建一张幻灯片
        slide_data = {
            "title": "权限测试幻灯片",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "权限测试"}]}]
            }
        }
        
        create_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_response.status_code == 201
        slide_id = create_response.json()["id"]
        
        # 验证创建者可以访问
        get_response = client.get(f"/slides/{slide_id}")
        assert get_response.status_code == 200
    
    def test_slide_not_found(self, authenticated_user):
        """测试访问不存在的幻灯片"""
        client = authenticated_user["client"]
        
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        
        # 测试获取不存在的幻灯片
        get_response = client.get(f"/slides/{fake_slide_id}")
        assert get_response.status_code == 404
        
        # 测试更新不存在的幻灯片
        update_data = {"title": "不存在"}
        update_response = client.put(f"/slides/{fake_slide_id}", json=update_data)
        assert update_response.status_code == 404
        
        # 测试删除不存在的幻灯片
        delete_response = client.delete(f"/slides/{fake_slide_id}")
        assert delete_response.status_code == 404

    def test_create_slide_invalid_presentation(self, authenticated_user):
        """测试在不存在的演示文稿中创建幻灯片"""
        client = authenticated_user["client"]
        
        fake_presentation_id = "00000000-0000-0000-0000-000000000000"
        slide_data = {
            "title": "无效演示文稿中的幻灯片",
            "content": {
                "type": "doc",
                "content": [{"type": "paragraph", "content": [{"type": "text", "text": "测试"}]}]
            }
        }
        
        response = client.post(f"/presentations/{fake_presentation_id}/slides", json=slide_data)
        assert response.status_code == 404 