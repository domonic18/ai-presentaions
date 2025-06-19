"""
基础API测试
验证服务器基本功能
"""

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


class TestBasicAPI:
    """基础API测试类"""
    
    def test_health_check(self):
        """测试健康检查接口"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """测试根路径接口"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert data["message"] == "AI幻灯片助手 API"
    
    def test_docs_endpoint(self):
        """测试API文档接口"""
        response = client.get("/api/v1/docs")
        assert response.status_code == 200
    
    def test_openapi_endpoint(self):
        """测试OpenAPI规范接口"""
        response = client.get("/api/v1/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data 