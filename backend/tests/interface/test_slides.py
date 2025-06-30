"""
幻灯片接口集成测试
测试幻灯片CRUD操作相关的API接口
"""

import pytest
from tests.conftest import HTTPTestClient


@pytest.mark.integration
@pytest.mark.slides
class TestSlidesMainPath:
    """幻灯片接口主路径测试类 - 测试正常的业务流程"""
    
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

    @pytest.fixture
    def test_slide(self, test_presentation):
        """创建测试用的幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": {
                "title": "测试幻灯片",
                "body": "这是一张测试幻灯片的内容"
            },
            "styles": {
                "background": "#ffffff",
                "color": "#333333"
            }
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert response.status_code == 201
        
        return {
            "slide_id": response.json()["id"],
            "presentation_id": presentation_id,
            "client": client
        }

    def test_create_slide_basic(self, test_presentation):
        """测试创建幻灯片基本功能"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": {
                "title": "新幻灯片",
                "body": "这是一张新创建的幻灯片"
            },
            "styles": {
                "background": "#ffffff"
            }
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        
        assert response.status_code == 201
        data = response.json()
        
        # 验证响应数据结构
        assert "id" in data
        assert data["slide_index"] == 0
        assert data["layout_type"] == 1
        assert data["content"]["title"] == "新幻灯片"
        assert data["content"]["body"] == "这是一张新创建的幻灯片"
        assert data["styles"]["background"] == "#ffffff"
        assert data["presentation_id"] == presentation_id
        assert "created_at" in data
        assert "updated_at" in data
        
        # 验证UUID格式
        assert len(data["id"]) == 36

    def test_create_slide_minimal_data(self, test_presentation):
        """测试最小数据创建幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        slide_data = {
            "slide_index": 1
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["slide_index"] == 1
        assert data["layout_type"] == 1  # 默认值
        assert data["content"] == {}  # 默认为空字典
        assert data["styles"] == {}  # 默认为空字典

    def test_create_slide_different_types(self, test_presentation):
        """测试创建不同类型的幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 测试不同的layout_type
        for layout_type in [1, 2, 3, 4, 5]:
            slide_data = {
                "slide_index": layout_type,
                "layout_type": layout_type,
                "content": {
                    "title": f"类型{layout_type}幻灯片",
                    "body": f"这是类型{layout_type}的幻灯片内容"
                }
            }
            
            response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
            
            assert response.status_code == 201
            data = response.json()
            assert data["layout_type"] == layout_type
            assert data["slide_index"] == layout_type

    def test_get_slide_success(self, test_slide):
        """测试获取幻灯片详情成功"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        presentation_id = test_slide["presentation_id"]
        
        response = client.get(f"/slides/{slide_id}")
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证响应结构
        assert data["id"] == slide_id
        assert data["presentation_id"] == presentation_id
        assert data["slide_index"] == 0
        assert data["layout_type"] == 1
        assert "content" in data
        assert "styles" in data
        assert "created_at" in data
        assert "updated_at" in data
        
        # 验证内容正确性
        assert data["content"]["title"] == "测试幻灯片"
        assert data["content"]["body"] == "这是一张测试幻灯片的内容"

    def test_update_slide_content(self, test_slide):
        """测试更新幻灯片内容"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        update_data = {
            "content": {
                "title": "更新后的标题",
                "body": "更新后的内容",
                "subtitle": "新增的副标题"
            }
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证更新成功
        assert data["content"]["title"] == "更新后的标题"
        assert data["content"]["body"] == "更新后的内容"
        assert data["content"]["subtitle"] == "新增的副标题"
        assert data["id"] == slide_id

    def test_update_slide_styles(self, test_slide):
        """测试更新幻灯片样式"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        update_data = {
            "styles": {
                "background": "#f0f0f0",
                "color": "#555555",
                "fontSize": "16px",
                "fontFamily": "Arial"
            }
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证样式更新成功
        assert data["styles"]["background"] == "#f0f0f0"
        assert data["styles"]["color"] == "#555555"
        assert data["styles"]["fontSize"] == "16px"
        assert data["styles"]["fontFamily"] == "Arial"

    def test_update_slide_layout_type(self, test_slide):
        """测试更新幻灯片布局类型"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        update_data = {
            "layout_type": 3
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证布局类型更新成功
        assert data["layout_type"] == 3
        assert data["id"] == slide_id

    def test_update_slide_complete(self, test_slide):
        """测试完整更新幻灯片（内容+样式+布局）"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        update_data = {
            "layout_type": 2,
            "content": {
                "title": "完整更新测试",
                "body": "所有字段都被更新",
                "items": ["项目1", "项目2", "项目3"]
            },
            "styles": {
                "background": "#e0e0e0",
                "textAlign": "center",
                "padding": "20px"
            }
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证所有字段都更新成功
        assert data["layout_type"] == 2
        assert data["content"]["title"] == "完整更新测试"
        assert data["content"]["body"] == "所有字段都被更新"
        assert data["content"]["items"] == ["项目1", "项目2", "项目3"]
        assert data["styles"]["background"] == "#e0e0e0"
        assert data["styles"]["textAlign"] == "center"
        assert data["styles"]["padding"] == "20px"

    def test_update_slide_partial(self, test_slide):
        """测试部分更新幻灯片"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        # 只更新内容，不更新样式和布局
        update_data = {
            "content": {
                "title": "部分更新测试"
            }
        }
        
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        
        # 验证只有指定字段更新
        assert data["content"]["title"] == "部分更新测试"
        # 原有样式应该保持不变
        assert data["styles"]["background"] == "#ffffff"
        assert data["styles"]["color"] == "#333333"

    def test_delete_slide_success(self, test_slide):
        """测试删除幻灯片成功"""
        client = test_slide["client"]
        slide_id = test_slide["slide_id"]
        
        # 删除幻灯片
        response = client.delete(f"/slides/{slide_id}")
        
        assert response.status_code == 204
        
        # 验证删除成功 - 再次获取应该返回404
        get_response = client.get(f"/slides/{slide_id}")
        assert get_response.status_code == 404

    def test_create_multiple_slides(self, test_presentation):
        """测试创建多张幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        created_slides = []
        
        # 创建5张幻灯片
        for i in range(5):
            slide_data = {
                "slide_index": i,
                "layout_type": (i % 5) + 1,  # 循环使用1-5的布局类型
                "content": {
                    "title": f"幻灯片 {i + 1}",
                    "body": f"这是第{i + 1}张幻灯片的内容"
                }
            }
            
            response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
            assert response.status_code == 201
            
            slide_data = response.json()
            created_slides.append(slide_data)
            
            # 验证每张幻灯片的基本信息
            assert slide_data["slide_index"] == i
            assert slide_data["layout_type"] == (i % 5) + 1
            assert slide_data["content"]["title"] == f"幻灯片 {i + 1}"
        
        # 验证创建了正确数量的幻灯片
        assert len(created_slides) == 5
        
        # 验证每张幻灯片都有唯一的ID
        slide_ids = [slide["id"] for slide in created_slides]
        assert len(set(slide_ids)) == 5  # 所有ID都不同


@pytest.mark.integration
@pytest.mark.slides
@pytest.mark.edge_cases
class TestSlidesEdgeCases:
    """幻灯片接口异常边界测试类 - 测试异常情况和边界条件"""
    
    @pytest.fixture
    def test_presentation(self, authenticated_user):
        """创建测试用的演示文稿"""
        client = authenticated_user["client"]
        
        presentation_data = {
            "title": "边界测试演示文稿",
            "description": "用于测试幻灯片边界情况",
            "theme_id": "default"
        }
        
        response = client.post("/presentations", json=presentation_data)
        assert response.status_code == 201
        
        return {
            "presentation_id": response.json()["id"],
            "client": client
        }

    def test_create_slide_invalid_presentation(self, authenticated_user):
        """测试在不存在的演示文稿中创建幻灯片"""
        client = authenticated_user["client"]
        
        fake_presentation_id = "00000000-0000-0000-0000-000000000000"
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": {
                "title": "无效演示文稿测试"
            }
        }
        
        response = client.post(f"/presentations/{fake_presentation_id}/slides", json=slide_data)
        assert response.status_code == 404

    def test_create_slide_unauthorized(self, client: HTTPTestClient):
        """测试未授权时创建幻灯片"""
        fake_presentation_id = "00000000-0000-0000-0000-000000000000"
        slide_data = {
            "slide_index": 0,
            "layout_type": 1
        }
        
        response = client.post(f"/presentations/{fake_presentation_id}/slides", json=slide_data)
        assert response.status_code in [401, 403]

    def test_create_slide_invalid_data(self, test_presentation):
        """测试创建幻灯片时传入无效数据"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 测试缺少必填字段slide_index
        invalid_data = {
            "layout_type": 1,
            "content": {
                "title": "缺少slide_index"
            }
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=invalid_data)
        assert response.status_code == 422

    def test_create_slide_negative_index(self, test_presentation):
        """测试创建负数索引的幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        slide_data = {
            "slide_index": -1,
            "layout_type": 1,
            "content": {
                "title": "负数索引测试"
            }
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        # 根据实际业务逻辑，可能允许负数索引或返回错误
        # 这里先记录实际行为
        assert response.status_code in [201, 422]

    def test_get_slide_not_found(self, authenticated_user):
        """测试获取不存在的幻灯片"""
        client = authenticated_user["client"]
        
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/slides/{fake_slide_id}")
        
        assert response.status_code == 404

    def test_get_slide_unauthorized(self, client: HTTPTestClient):
        """测试未授权时获取幻灯片"""
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/slides/{fake_slide_id}")
        
        assert response.status_code in [401, 403]

    def test_get_slide_invalid_uuid(self, authenticated_user):
        """测试获取无效UUID格式的幻灯片"""
        client = authenticated_user["client"]
        
        invalid_id = "invalid-uuid-format"
        response = client.get(f"/slides/{invalid_id}")
        
        # 可能返回422（验证错误）、404（不存在）或500（内部错误）
        assert response.status_code in [404, 422, 500]

    def test_update_slide_not_found(self, authenticated_user):
        """测试更新不存在的幻灯片"""
        client = authenticated_user["client"]
        
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        update_data = {
            "content": {
                "title": "更新不存在的幻灯片"
            }
        }
        
        response = client.put(f"/slides/{fake_slide_id}", json=update_data)
        assert response.status_code == 404

    def test_update_slide_unauthorized(self, client: HTTPTestClient):
        """测试未授权时更新幻灯片"""
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        update_data = {
            "content": {
                "title": "未授权更新"
            }
        }
        
        response = client.put(f"/slides/{fake_slide_id}", json=update_data)
        assert response.status_code in [401, 403]

    def test_update_slide_empty_data(self, test_presentation):
        """测试更新幻灯片时传入空数据"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 先创建一张幻灯片
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": {
                "title": "原始标题"
            }
        }
        
        create_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_response.status_code == 201
        slide_id = create_response.json()["id"]
        
        # 传入空数据进行更新
        update_data = {}
        response = client.put(f"/slides/{slide_id}", json=update_data)
        
        # 应该成功，但内容不变
        assert response.status_code == 200
        data = response.json()
        assert data["content"]["title"] == "原始标题"

    def test_delete_slide_not_found(self, authenticated_user):
        """测试删除不存在的幻灯片"""
        client = authenticated_user["client"]
        
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/slides/{fake_slide_id}")
        
        assert response.status_code == 404

    def test_delete_slide_unauthorized(self, client: HTTPTestClient):
        """测试未授权时删除幻灯片"""
        fake_slide_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/slides/{fake_slide_id}")
        
        assert response.status_code in [401, 403]

    def test_slide_access_control(self, client: HTTPTestClient, multiple_users):
        """测试幻灯片访问控制 - 用户不能访问其他用户的幻灯片"""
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
        
        # 用户1创建演示文稿和幻灯片
        client.set_auth_token(token1)
        presentation_data = {
            "title": "用户1的私有演示文稿",
            "description": "只有用户1能访问"
        }
        
        create_pres_response = client.post("/presentations", json=presentation_data)
        assert create_pres_response.status_code == 201
        presentation_id = create_pres_response.json()["id"]
        
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": {
                "title": "用户1的私有幻灯片"
            }
        }
        
        create_slide_response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        assert create_slide_response.status_code == 201
        slide_id = create_slide_response.json()["id"]
        
        # 用户2尝试访问用户1的幻灯片，应该失败
        client.set_auth_token(token2)
        
        # 获取幻灯片
        get_response = client.get(f"/slides/{slide_id}")
        assert get_response.status_code == 404  # 不存在或无权访问
        
        # 更新幻灯片
        update_data = {"content": {"title": "恶意更新"}}
        update_response = client.put(f"/slides/{slide_id}", json=update_data)
        assert update_response.status_code == 404  # 不存在或无权访问
        
        # 删除幻灯片
        delete_response = client.delete(f"/slides/{slide_id}")
        assert delete_response.status_code == 404  # 不存在或无权访问

    def test_create_slide_large_content(self, test_presentation):
        """测试创建包含大量内容的幻灯片"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 创建大量内容
        large_content = {
            "title": "大内容测试" * 100,  # 很长的标题
            "body": "这是一段很长的内容。" * 1000,  # 很长的正文
            "items": [f"项目{i}" for i in range(1000)],  # 大量项目
            "metadata": {f"key{i}": f"value{i}" for i in range(100)}  # 大量元数据
        }
        
        slide_data = {
            "slide_index": 0,
            "layout_type": 1,
            "content": large_content
        }
        
        response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
        
        # 可能成功创建或因内容过大失败
        assert response.status_code in [201, 413, 422]
        
        if response.status_code == 201:
            # 如果创建成功，验证内容正确性
            data = response.json()
            assert len(data["content"]["items"]) == 1000
            assert len(data["content"]["metadata"]) == 100

    def test_concurrent_slide_operations(self, test_presentation):
        """测试并发幻灯片操作"""
        client = test_presentation["client"]
        presentation_id = test_presentation["presentation_id"]
        
        # 快速连续创建多张幻灯片
        created_slides = []
        for i in range(10):
            slide_data = {
                "slide_index": i,
                "layout_type": 1,
                "content": {
                    "title": f"并发测试幻灯片 {i}"
                }
            }
            
            response = client.post(f"/presentations/{presentation_id}/slides", json=slide_data)
            if response.status_code == 201:
                created_slides.append(response.json())
        
        # 验证至少创建了一些幻灯片
        assert len(created_slides) > 0
        
        # 验证每个创建的幻灯片都有正确的信息
        for i, slide in enumerate(created_slides):
            assert slide["slide_index"] == i
            assert slide["content"]["title"] == f"并发测试幻灯片 {i}" 