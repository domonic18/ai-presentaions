"""
测试专用的 mock 工具和辅助函数
提供常用的 mock 对象和装饰器，供所有测试使用
"""

import functools
from typing import Any, Dict, Optional, Callable
from unittest.mock import MagicMock, patch

class MockBuilder:
    """Mock对象构建器 - 用于创建常用的mock对象"""
    
    @staticmethod
    def create_mock_storage():
        """创建存储服务的mock对象"""
        mock = MagicMock()
        
        # 模拟文件操作
        mock.upload_file.return_value = "test-file-url"
        mock.delete_file.return_value = True
        mock.get_file_url.return_value = "test-file-url"
        mock.file_exists.return_value = True
        
        return mock
    
    @staticmethod
    def create_mock_service(service_name: str):
        """创建通用服务的mock对象"""
        mock = MagicMock()
        mock.__class__.__name__ = service_name
        return mock
    
    @staticmethod
    def create_mock_repository():
        """创建数据库仓库的mock对象"""
        mock = MagicMock()
        
        # 模拟基本的CRUD操作
        mock.create.return_value = {"id": "test-id"}
        mock.get.return_value = {"id": "test-id"}
        mock.update.return_value = {"id": "test-id"}
        mock.delete.return_value = True
        mock.list.return_value = []
        
        return mock

def mock_dependency(target: str) -> Callable:
    """
    装饰器：mock依赖注入
    用于替换FastAPI的Depends注入
    
    使用示例：
    @mock_dependency("app.services.storage.get_storage_service")
    def test_upload_file(mock_storage):
        assert mock_storage.upload_file.called
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with patch(target) as mock:
                return func(mock, *args, **kwargs)
        return wrapper
    return decorator

def mock_config(config_dict: Dict[str, Any]) -> Callable:
    """
    装饰器：mock配置
    用于替换settings配置对象
    
    使用示例：
    @mock_config({"storage": {"type": "local"}})
    def test_storage_config(self, mock_settings):
        assert mock_settings.storage.type == "local"
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with patch("app.core.config.settings") as mock_settings:
                # 设置配置属性
                for key, value in config_dict.items():
                    if isinstance(value, dict):
                        for k, v in value.items():
                            setattr(mock_settings, f"{key}_{k}", v)
                    else:
                        setattr(mock_settings, key, value)
                # 调用原始函数
                kwargs['mock_settings'] = mock_settings
                return func(*args, **kwargs)
        return wrapper
    return decorator

def mock_external_service(service_url: str, response_data: Dict[str, Any], status_code: int = 200) -> Callable:
    """
    装饰器：mock外部服务
    用于模拟HTTP请求响应
    
    使用示例：
    @mock_external_service("https://api.example.com", {"status": "success"})
    def test_api_call(mock_response):
        assert mock_response.json()["status"] == "success"
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with patch("requests.request") as mock_request:
                mock_response = MagicMock()
                mock_response.status_code = status_code
                mock_response.json.return_value = response_data
                mock_request.return_value = mock_response
                return func(mock_response, *args, **kwargs)
        return wrapper
    return decorator

class AsyncMockResponse:
    """异步HTTP响应mock对象"""
    def __init__(self, status_code: int = 200, json_data: Optional[Dict[str, Any]] = None):
        self.status_code = status_code
        self._json_data = json_data or {}
    
    async def json(self) -> Dict[str, Any]:
        return self._json_data
    
    async def text(self) -> str:
        return str(self._json_data)
    
    async def read(self) -> bytes:
        return str(self._json_data).encode()
    
    async def close(self):
        pass

def mock_async_response(status_code: int = 200, json_data: Optional[Dict[str, Any]] = None) -> AsyncMockResponse:
    """创建异步HTTP响应mock对象"""
    return AsyncMockResponse(status_code, json_data)

def mock_async_client() -> MagicMock:
    """创建异步HTTP客户端mock对象"""
    mock = MagicMock()
    mock.get.return_value = AsyncMockResponse()
    mock.post.return_value = AsyncMockResponse()
    mock.put.return_value = AsyncMockResponse()
    mock.delete.return_value = AsyncMockResponse()
    return mock
