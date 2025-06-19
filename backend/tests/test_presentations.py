"""
幻灯片接口测试
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.presentation import Presentation
from app.models.user import User


# 创建测试版本的PresentationService
class TestPresentationService:
    """测试版本的幻灯片服务"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_presentations(self, user_id: str, page: int = 1, size: int = 10, search: str = None):
        """获取用户幻灯片列表"""
        from app.schemas.presentation import PresentationResponse
        
        query = self.db.query(Presentation).filter(Presentation.user_id == user_id)
        
        if search:
            query = query.filter(
                Presentation.title.contains(search) |
                Presentation.description.contains(search)
            )
        
        total = query.count()
        offset = (page - 1) * size
        presentations = query.order_by(Presentation.updated_at.desc()).offset(offset).limit(size).all()
        
        # 转换为响应模型
        presentation_responses = [
            PresentationResponse(
                id=p.id,
                title=p.title,
                description=p.description or "",
                theme_id=p.theme_id,
                user_id=p.user_id,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in presentations
        ]
        
        return presentation_responses, total
    
    def create_presentation(self, user_id: str, title: str, description: str = "", theme_id: str = None):
        """创建幻灯片"""
        from app.schemas.presentation import PresentationResponse
        import uuid
        
        presentation = Presentation(
            id=str(uuid.uuid4()),
            title=title,
            description=description,
            theme_id=theme_id,
            user_id=user_id
        )
        
        self.db.add(presentation)
        self.db.commit()
        self.db.refresh(presentation)
        
        return PresentationResponse(
            id=presentation.id,
            title=presentation.title,
            description=presentation.description or "",
            theme_id=presentation.theme_id,
            user_id=presentation.user_id,
            created_at=presentation.created_at,
            updated_at=presentation.updated_at
        )


class TestPresentations:
    """幻灯片接口测试类"""
    
    def test_get_presentations_success(self, client: TestClient, authenticated_user):
        """测试获取用户幻灯片列表成功"""
        user, token = authenticated_user
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/presentations", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "presentations" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
        assert isinstance(data["presentations"], list)
    
    def test_get_presentations_with_pagination(self, client: TestClient, authenticated_user, db_session):
        """测试幻灯片列表分页"""
        user, token = authenticated_user
        
        # 创建多个幻灯片
        service = TestPresentationService(db_session)
        for i in range(5):
            service.create_presentation(
                user_id=user.id,
                title=f"测试幻灯片 {i+1}",
                description=f"描述 {i+1}"
            )
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/presentations?page=1&size=3", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert data["page"] == 1
        assert data["size"] == 3
        assert len(data["presentations"]) == 3
    
    def test_get_presentations_with_search(self, client: TestClient, authenticated_user, db_session):
        """测试幻灯片列表搜索"""
        user, token = authenticated_user
        
        # 创建测试幻灯片
        service = TestPresentationService(db_session)
        service.create_presentation(
            user_id=user.id,
            title="React教程",
            description="前端开发教程"
        )
        service.create_presentation(
            user_id=user.id,
            title="Python基础",
            description="后端开发教程"
        )
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/api/v1/presentations?search=React", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["presentations"][0]["title"] == "React教程"
    
    def test_get_presentations_unauthorized(self, client: TestClient):
        """测试未认证时获取幻灯片列表"""
        response = client.get("/api/v1/presentations")
        assert response.status_code == 403
    
    def test_create_presentation_success(self, client: TestClient, authenticated_user):
        """测试创建幻灯片成功"""
        user, token = authenticated_user
        
        presentation_data = {
            "title": "我的第一个幻灯片",
            "description": "这是一个测试幻灯片",
            "theme_id": "professional"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/presentations", json=presentation_data, headers=headers)
        
        # 调试信息
        print(f"Response status: {response.status_code}")
        print(f"Response headers: {response.headers}")
        print(f"Response text: {response.text}")

        assert response.status_code == 201
        data = response.json()

        # 验证响应数据
        assert data["title"] == presentation_data["title"]
        assert data["description"] == presentation_data["description"]
        assert data["theme_id"] == presentation_data["theme_id"]
        assert "id" in data
        assert data["user_id"] == str(user.id)
    
    def test_create_presentation_minimal(self, client: TestClient, authenticated_user):
        """测试最小参数创建幻灯片"""
        user, token = authenticated_user
        
        presentation_data = {
            "title": "简单幻灯片"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/presentations", json=presentation_data, headers=headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == presentation_data["title"]
        assert data["description"] == ""
        assert data["theme_id"] is None
    
    def test_create_presentation_with_theme(self, client: TestClient, authenticated_user):
        """测试指定主题创建幻灯片"""
        user, token = authenticated_user
        
        presentation_data = {
            "title": "商务幻灯片",
            "description": "商务展示用",
            "theme_id": "business-pro"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/presentations", json=presentation_data, headers=headers)
        
        assert response.status_code == 201
        data = response.json()
        assert data["theme_id"] == "business-pro"
    
    def test_create_presentation_invalid_title(self, client: TestClient, authenticated_user):
        """测试无效标题创建幻灯片"""
        user, token = authenticated_user
        
        presentation_data = {
            "title": "",  # 空标题
            "description": "测试描述"
        }
        
        headers = {"Authorization": f"Bearer {token}"}
        response = client.post("/api/v1/presentations", json=presentation_data, headers=headers)
        
        assert response.status_code == 422  # 验证错误
    
    def test_create_presentation_unauthorized(self, client: TestClient):
        """测试未认证时创建幻灯片"""
        presentation_data = {
            "title": "未授权测试",
            "description": "这应该失败"
        }
        
        response = client.post("/api/v1/presentations", json=presentation_data)
        assert response.status_code == 403 