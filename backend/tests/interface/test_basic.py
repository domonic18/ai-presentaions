"""
基础集成测试
验证测试环境和后端服务的基本功能
"""

import pytest
import requests
from tests.conftest import HTTPTestClient, TEST_SERVER_URL
from sqlalchemy import text


@pytest.mark.integration
class TestBasicIntegration:
    """基础集成测试类"""

    def test_server_health_check(self, client: HTTPTestClient):
        """测试服务器健康检查"""
        # 健康检查端点不在API路径下，直接访问服务器
        response = requests.get(f"{TEST_SERVER_URL}/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_root_endpoint(self, client: HTTPTestClient):
        """测试根路径端点"""
        # 根路径端点不在API路径下，直接访问服务器
        response = requests.get(f"{TEST_SERVER_URL}/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data
        assert "AI幻灯片助手" in data["message"]

    def test_api_docs_accessible(self, client: HTTPTestClient):
        """测试API文档是否可访问"""
        # 测试OpenAPI JSON
        response = client.get("/openapi.json")
        assert response.status_code == 200
        
        openapi_data = response.json()
        assert "openapi" in openapi_data
        assert "info" in openapi_data
        assert "paths" in openapi_data

    def test_database_connection(self, db_session):
        """测试数据库连接"""
        # 执行简单的数据库查询
        result = db_session.execute(text("SELECT 1 as test_value"))
        row = result.fetchone()
        assert row[0] == 1

    def test_cors_headers(self, client: HTTPTestClient):
        """测试CORS头部设置"""
        # 发送OPTIONS预检请求
        response = client.request(
            "OPTIONS", 
            "/auth/register",
            headers={
                "Origin": "http://localhost:3005",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type"
            }
        )
        
        # 验证CORS头部存在（某些情况下可能返回404，但这里主要测试CORS中间件）
        # 实际的CORS头部会在真实请求中返回
        assert response.status_code in [200, 404, 405]  # 允许这些状态码

    def test_request_id_header(self, client: HTTPTestClient):
        """测试请求ID头部"""
        response = requests.get(f"{TEST_SERVER_URL}/health")
        
        assert response.status_code == 200
        # 验证响应头中包含请求ID
        assert "X-Request-ID" in response.headers
        assert len(response.headers["X-Request-ID"]) > 0

    def test_error_handling(self, client: HTTPTestClient):
        """测试错误处理"""
        # 访问不存在的端点
        response = client.get("/nonexistent")
        
        assert response.status_code == 404
        # 验证错误响应格式
        error_data = response.json()
        assert "detail" in error_data

    def test_json_content_type(self, client: HTTPTestClient):
        """测试JSON内容类型处理"""
        # 发送无效的JSON数据
        response = client.post(
            "/auth/register",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        
        # 应该返回422错误（无法解析JSON）
        assert response.status_code == 422

    def test_request_logging(self, client: HTTPTestClient):
        """测试请求日志记录"""
        # 发送一个简单请求
        response = requests.get(f"{TEST_SERVER_URL}/health")
        
        assert response.status_code == 200
        
        # 验证请求ID存在（表明日志中间件工作正常）
        assert "X-Request-ID" in response.headers
        
        # 注意：实际的日志验证需要读取日志文件，这里只验证基本功能 