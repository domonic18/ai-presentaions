"""
pytest配置文件 - 集成测试
采用真实HTTP请求的方式进行完整的端到端测试
"""

import os
import pytest
import requests
import time
import uuid
from typing import Dict, Any, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.security import get_password_hash
from app.models.user import User
from tests.unit.test_database import create_test_database, setup_test_database, truncate_test_tables


# 测试服务器配置
TEST_SERVER_URL = "http://localhost:8000"
TEST_API_BASE = f"{TEST_SERVER_URL}/api/v1"

# 强制使用测试数据库
os.environ["DB_NAME"] = "ai_ppt_test_db"


class HTTPTestClient:
    """HTTP测试客户端类 - 封装HTTP请求"""
    
    def __init__(self, base_url: str = TEST_API_BASE, default_timeout: int = 180):
        self.base_url = base_url
        self.default_timeout = default_timeout
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
    
    def request(self, method: str, path: str, **kwargs) -> requests.Response:
        """发送HTTP请求"""
        url = f"{self.base_url}{path}"
        # 如果没有指定timeout，使用默认超时
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.default_timeout
        return self.session.request(method, url, **kwargs)
    
    def get(self, path: str, **kwargs) -> requests.Response:
        """GET请求"""
        return self.request("GET", path, **kwargs)
    
    def post(self, path: str, **kwargs) -> requests.Response:
        """POST请求"""
        return self.request("POST", path, **kwargs)
    
    def put(self, path: str, **kwargs) -> requests.Response:
        """PUT请求"""
        return self.request("PUT", path, **kwargs)
    
    def delete(self, path: str, **kwargs) -> requests.Response:
        """DELETE请求"""
        return self.request("DELETE", path, **kwargs)
    
    def upload_file(self, path: str, files: dict, **kwargs) -> requests.Response:
        """文件上传请求 - 确保认证头部正确传递"""
        url = f"{self.base_url}{path}"
        
        # 创建新的headers，只保留认证头部
        headers = {}
        if "Authorization" in self.session.headers:
            headers["Authorization"] = self.session.headers["Authorization"]
        
        # 合并额外的头部
        if "headers" in kwargs:
            headers.update(kwargs["headers"])
            del kwargs["headers"]
        
        # 设置默认超时
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.default_timeout
        
        # 直接使用requests.post，让它自动设置multipart Content-Type
        return requests.post(url, files=files, headers=headers, **kwargs)
    
    def set_auth_token(self, token: str):
        """设置认证令牌"""
        self.session.headers["Authorization"] = f"Bearer {token}"
    
    def clear_auth_token(self):
        """清除认证令牌"""
        if "Authorization" in self.session.headers:
            del self.session.headers["Authorization"]


def wait_for_server(url: str, timeout: int = 30) -> bool:
    """等待服务器启动"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(f"{url}/health", timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.RequestException:
            pass
        time.sleep(1)
    return False


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """设置测试环境 - 会话级别的fixture"""
    print("\n🔧 设置测试环境...")
    
    # 创建并设置测试数据库
    try:
        create_test_database()
        setup_test_database()
        print("✅ 测试数据库设置完成")
    except Exception as e:
        pytest.fail(f"❌ 测试数据库设置失败: {e}")
    
    # 检查测试服务器是否运行
    if not wait_for_server(TEST_SERVER_URL):
        pytest.fail(f"❌ 测试服务器未运行，请先启动后端服务: {TEST_SERVER_URL}")
    
    print("✅ 测试服务器连接成功")
    
    yield
    
    print("\n🧹 清理测试环境...")


@pytest.fixture(scope="function")
def clean_database():
    """清理测试数据库 - 每个测试函数前执行"""
    try:
        truncate_test_tables()
    except Exception as e:
        pytest.fail(f"❌ 数据库清理失败: {e}")
    
    yield
    
    # 测试后也清理一次，确保环境整洁
    try:
        truncate_test_tables()
    except Exception:
        pass  # 测试后清理失败不影响测试结果


@pytest.fixture(scope="function")
def client(clean_database):
    """测试客户端fixture"""
    return HTTPTestClient()


@pytest.fixture(scope="function")
def db_session():
    """直接数据库会话 - 用于数据准备和验证"""
    engine = create_engine(settings.test_database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture
def test_user_data():
    """测试用户数据"""
    return {
        "email": f"testuser-{uuid.uuid4().hex[:8]}@example.com",
        "password": "testpassword123",
        "full_name": "测试用户"
    }


@pytest.fixture
def registered_user(client: HTTPTestClient, test_user_data: Dict[str, Any]):
    """已注册的测试用户"""
    # 注册用户
    response = client.post("/auth/register", json=test_user_data)
    if response.status_code != 201:
        pytest.fail(f"用户注册失败: {response.status_code} - {response.text}")
    
    user_info = response.json()
    user_info["password"] = test_user_data["password"]  # 保存密码用于登录
    
    return user_info


@pytest.fixture
def authenticated_user(client: HTTPTestClient, registered_user: Dict[str, Any]):
    """已认证的测试用户"""
    # 登录获取token
    login_data = {
        "username": registered_user["email"],
        "password": registered_user["password"]
    }
    
    response = client.post(
        "/auth/login",
        data=login_data,
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    
    if response.status_code != 200:
        pytest.fail(f"用户登录失败: {response.status_code} - {response.text}")
    
    token_data = response.json()
    
    # 设置认证令牌
    client.set_auth_token(token_data["access_token"])
    
    return {
        "user": registered_user,
        "token": token_data["access_token"],
        "client": client
    }


@pytest.fixture
def multiple_users(client: HTTPTestClient):
    """创建多个测试用户"""
    users = []
    
    for i in range(3):
        user_data = {
            "email": f"user{i}-{uuid.uuid4().hex[:8]}@example.com",
            "password": f"password{i}123",
            "full_name": f"测试用户{i}"
        }
        
        # 注册用户
        response = client.post("/auth/register", json=user_data)
        if response.status_code != 201:
            pytest.fail(f"批量用户注册失败: {response.status_code} - {response.text}")
        
        user_info = response.json()
        user_info["password"] = user_data["password"]
        users.append(user_info)
    
    return users


# 测试标记配置
def pytest_configure(config):
    """配置pytest标记"""
    config.addinivalue_line("markers", "integration: 集成测试")
    config.addinivalue_line("markers", "auth: 认证相关测试")
    config.addinivalue_line("markers", "users: 用户管理测试")
    config.addinivalue_line("markers", "presentations: 幻灯片管理测试")
    config.addinivalue_line("markers", "files: 文件上传测试")
    config.addinivalue_line("markers", "slow: 慢速测试")
    config.addinivalue_line("markers", "models: AI模型相关测试")
    config.addinivalue_line("markers", "generation: 内容生成相关测试")
    config.addinivalue_line("markers", "outline: 大纲生成相关测试")
    config.addinivalue_line("markers", "streaming: 流式生成测试")
    config.addinivalue_line("markers", "ai_service: AI服务单元测试")
    config.addinivalue_line("markers", "config: 配置相关测试")
    config.addinivalue_line("markers", "image_generation: 图像生成测试")
    config.addinivalue_line("markers", "text_generation: 文本生成测试")
    config.addinivalue_line("markers", "mlflow: MLflow集成测试")
    config.addinivalue_line("markers", "openai: OpenAI API集成测试")
    config.addinivalue_line("markers", "unit: 单元测试")


# 测试运行前的检查
def pytest_sessionstart(session):
    """测试会话开始前的检查"""
    print(f"\n🚀 开始集成测试")
    print(f"📡 测试服务器: {TEST_SERVER_URL}")
    print(f"🗄️ 测试数据库: {settings.test_database_url}")


def pytest_sessionfinish(session, exitstatus):
    """测试会话结束后的清理"""
    print(f"\n✅ 测试完成，退出状态: {exitstatus}") 