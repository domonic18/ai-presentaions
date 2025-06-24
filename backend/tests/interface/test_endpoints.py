"""
API端点测试
验证关键API接口功能
"""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


class TestAPIEndpoints:
    """API端点测试类"""
    
    def test_health_endpoint(self):
        """测试健康检查端点"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print("✅ 健康检查端点正常")
    
    def test_root_endpoint(self):
        """测试根端点"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["message"] == "AI幻灯片助手 API"
        print("✅ 根端点正常")
    
    def test_api_docs_endpoints(self):
        """测试API文档端点"""
        # 测试OpenAPI文档
        response = client.get("/api/v1/docs")
        assert response.status_code == 200
        
        # 测试OpenAPI规范
        response = client.get("/api/v1/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        print("✅ API文档端点正常")
    
    def test_auth_endpoints_exist(self):
        """测试认证端点是否存在"""
        # 测试注册端点（应该返回422因为没有请求体）
        response = client.post("/api/v1/auth/register")
        assert response.status_code == 422  # 验证错误是预期的
        
        # 测试登录端点
        response = client.post("/api/v1/auth/login")
        assert response.status_code == 422  # 验证错误是预期的
        
        print("✅ 认证端点存在")
    
    def test_user_endpoints_require_auth(self):
        """测试用户端点需要认证"""
        response = client.get("/api/v1/users/me")
        assert response.status_code == 403  # 未认证/权限不足
        print("✅ 用户端点正确要求认证")
    
    def test_presentations_endpoints_require_auth(self):
        """测试幻灯片端点需要认证"""
        response = client.get("/api/v1/presentations")
        assert response.status_code == 403  # 未认证/权限不足
        
        response = client.post("/api/v1/presentations")
        assert response.status_code == 403  # 未认证/权限不足
        
        print("✅ 幻灯片端点正确要求认证")
    
    def test_files_endpoints_require_auth(self):
        """测试文件上传端点需要认证"""
        response = client.post("/api/v1/files/upload")
        assert response.status_code == 403  # 未认证/权限不足
        print("✅ 文件上传端点正确要求认证") 