# AI幻灯片助手 - 集成测试指南

## 概述

本项目采用**真正的集成测试**方法，通过向运行中的后端服务发送实际HTTP请求来测试完整的业务流程。这种方法确保了测试的真实性和有效性，适合CI/CD流程。

## 测试特点

- ✅ **真实HTTP请求**：不使用Mock，通过requests库向真实服务发送请求
- ✅ **完整业务流程**：测试端到端的用户场景
- ✅ **数据库清理**：每个测试前后自动清理数据，确保测试独立性
- ✅ **环境隔离**：使用独立的测试数据库
- ✅ **CI/CD友好**：稳定可靠，适合自动化流程

## 环境要求

### 1. 数据库设置
确保PostgreSQL服务运行，并且有创建数据库的权限：

```bash
# 确保PostgreSQL服务运行
brew services start postgresql  # macOS
# 或
sudo systemctl start postgresql  # Linux

# 创建测试数据库（自动执行）
# 测试框架会自动创建 ai_ppt_test_db 数据库
```

### 2. 依赖安装
```bash
cd backend
pip install -r requirements.txt
```

### 3. 启动后端服务
测试需要真实的后端服务运行：

```bash
cd backend
python main.py
```

服务应该在 `http://localhost:8000` 运行。

## 运行测试

### 方法一：使用测试运行脚本（推荐）

```bash
cd backend

# 运行所有测试
python run_tests.py

# 运行特定测试文件
python run_tests.py -f test_auth.py
python run_tests.py -f test_presentations.py
python run_tests.py -f test_ai_service.py

# 运行特定标记的测试
python run_tests.py -m auth          # 认证测试
python run_tests.py -m integration   # 集成测试
python run_tests.py -m unit          # 单元测试
python run_tests.py -m models        # AI模型测试
python run_tests.py -m generation    # AI生成测试
python run_tests.py -m streaming     # 流式生成测试

# 只设置测试环境（不运行测试）
python run_tests.py -s

# 安静模式
python run_tests.py -q
```

### 方法二：直接使用pytest

```bash
cd backend

# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试文件
python -m pytest tests/test_auth.py -v

# 运行特定测试方法
python -m pytest tests/test_auth.py::TestAuthIntegration::test_user_registration_flow -v

# 运行带标记的测试
python -m pytest -m auth -v
python -m pytest -m integration -v
```

## 测试结构

```
tests/
├── conftest.py              # 测试配置和fixtures
├── test_database.py         # 数据库管理工具
├── test_basic.py           # 基础功能测试
├── test_auth.py            # 认证功能测试
├── test_users.py           # 用户管理测试
├── test_presentations.py   # 幻灯片管理测试（集成测试）
├── test_ai_service.py      # AI服务单元测试
├── test_files.py           # 文件上传测试
└── README.md               # 本文件
```

## 测试标记

- `@pytest.mark.integration` - 集成测试
- `@pytest.mark.unit` - 单元测试
- `@pytest.mark.auth` - 认证相关测试
- `@pytest.mark.users` - 用户管理测试
- `@pytest.mark.presentations` - 幻灯片管理测试
- `@pytest.mark.models` - AI模型相关测试
- `@pytest.mark.generation` - AI生成相关测试
- `@pytest.mark.streaming` - 流式生成测试
- `@pytest.mark.ai_service` - AI服务单元测试
- `@pytest.mark.config` - 配置相关测试
- `@pytest.mark.files` - 文件上传测试
- `@pytest.mark.slow` - 慢速测试

## Fixtures说明

### 核心Fixtures

- `client`: 测试客户端，封装HTTP请求
- `clean_database`: 清理测试数据库
- `db_session`: 直接数据库会话

### 用户相关Fixtures

- `test_user_data`: 测试用户数据
- `registered_user`: 已注册的测试用户
- `authenticated_user`: 已认证的测试用户（包含token）
- `multiple_users`: 多个测试用户

## 编写测试的最佳实践

### 1. 测试类结构
```python
@pytest.mark.integration
@pytest.mark.auth
class TestAuthIntegration:
    """认证功能集成测试类"""
    
    def test_user_registration_flow(self, client: TestClient):
        """测试用户注册完整流程"""
        # 1. 准备测试数据
        user_data = {...}
        
        # 2. 发送请求
        response = client.post("/auth/register", json=user_data)
        
        # 3. 验证响应
        assert response.status_code == 201
        
        # 4. 验证业务逻辑
        ...
```

### 2. 使用描述性的测试名称
- ✅ `test_user_registration_flow`
- ✅ `test_duplicate_email_registration`
- ❌ `test_register`
- ❌ `test_user1`

### 3. 完整的业务流程测试
```python
def test_complete_auth_workflow(self, client: TestClient):
    """测试完整的认证工作流程"""
    # 1. 注册用户
    register_response = client.post("/auth/register", json=user_data)
    assert register_response.status_code == 201
    
    # 2. 登录获取token
    login_response = client.post("/auth/login", data=login_data)
    assert login_response.status_code == 200
    
    # 3. 使用token访问受保护资源
    client.set_auth_token(token)
    profile_response = client.get("/users/me")
    assert profile_response.status_code == 200
    
    # 4. 验证数据一致性
    ...
```

### 4. 错误场景测试
```python
def test_invalid_email_registration(self, client: TestClient):
    """测试无效邮箱格式注册"""
    invalid_emails = ["invalid-email", "@example.com", "user@"]
    
    for invalid_email in invalid_emails:
        response = client.post("/auth/register", json={
            "email": invalid_email, ...
        })
        assert response.status_code == 422
```

## 故障排除

### 常见问题

1. **测试卡住不返回**
   - 确保后端服务正在运行
   - 检查数据库连接是否正常
   - 查看后端服务日志

2. **数据库连接错误**
   ```bash
   # 检查PostgreSQL服务状态
   brew services list | grep postgresql
   
   # 重启PostgreSQL服务
   brew services restart postgresql
   ```

3. **测试数据污染**
   ```bash
   # 手动清理测试数据库
   python tests/test_database.py truncate
   ```

4. **端口冲突**
   - 确保8000端口没有被其他服务占用
   - 或修改测试配置中的服务器URL

### 调试技巧

1. **查看详细错误信息**
   ```bash
   python -m pytest tests/test_auth.py -v -s --tb=long
   ```

2. **运行单个测试**
   ```bash
   python -m pytest tests/test_auth.py::TestAuthIntegration::test_user_registration_flow -v -s
   ```

3. **查看后端日志**
   ```bash
   tail -f workspace/log/backend.log
   ```

## CI/CD集成

### GitHub Actions示例

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        cd backend
        pip install -r requirements.txt
    
    - name: Start backend service
      run: |
        cd backend
        python main.py &
        sleep 10
    
    - name: Run tests
      run: |
        cd backend
        python run_tests.py
```

## 测试数据管理

测试框架会自动：
- 创建独立的测试数据库 `ai_ppt_test_db`
- 在每个测试前清理数据
- 在测试后清理数据

手动数据库操作：
```bash
cd backend

# 创建测试数据库
python tests/test_database.py create

# 清理测试数据
python tests/test_database.py truncate

# 检查测试数据
python tests/test_database.py check

# 删除测试数据库
python tests/test_database.py drop
```

## 新增功能测试说明

### AI模型管理测试 (`TestPresentationModels`)

测试AI模型配置和获取功能：

```bash
# 运行AI模型相关测试
python -m pytest -m models -v

# 测试内容包括：
# - 获取可用模型列表
# - 模型信息结构验证
# - 敏感信息过滤
# - 权限控制
```

**主要测试点：**
- ✅ 获取可用AI模型列表 (`GET /presentations/models`)
- ✅ 验证返回的模型信息结构完整性
- ✅ 确保API密钥等敏感信息不暴露给客户端
- ✅ 验证权限控制（需要认证）

### AI生成功能测试 (`TestPresentationGeneration`)

测试AI生成任务的创建和管理：

```bash
# 运行AI生成相关测试
python -m pytest -m generation -v

# 测试内容包括：
# - 创建生成任务
# - 指定模型生成
# - 生成状态查询
# - 访问权限控制
```

**主要测试点：**
- ✅ 创建AI生成任务 (`POST /presentations/generate`)
- ✅ 支持指定模型名称的生成任务
- ✅ 获取生成任务状态 (`GET /presentations/generate/status/{token}`)
- ✅ 用户间的访问权限隔离
- ✅ 参数验证和错误处理

### 流式生成测试 (`TestPresentationStreaming`)

测试实时流式生成功能：

```bash
# 运行流式生成测试
python -m pytest -m streaming -v

# 测试内容包括：
# - 流式响应格式验证
# - 指定模型的流式生成
# - 会话管理
# - 错误处理
```

**主要测试点：**
- ✅ 流式生成接口 (`GET /presentations/generate/stream/{token}`)
- ✅ 验证Server-Sent Events响应格式
- ✅ 支持模型名称参数
- ✅ 会话token验证和安全控制
- ✅ 无效session处理

### AI服务单元测试 (`TestPresentationAIService`)

测试AI服务的核心逻辑：

```bash
# 运行AI服务单元测试
python -m pytest -m ai_service -v

# 测试内容包括：
# - 模型配置管理
# - 模型查找和验证
# - 内容生成逻辑
# - 错误处理机制
```

**主要测试点：**
- ✅ 模型配置初始化和验证
- ✅ 动态模型选择机制
- ✅ 内容生成流的Mock测试
- ✅ 错误场景处理
- ✅ 状态机集成

### 配置管理测试 (`TestAIConfiguration`)

测试AI配置系统：

```bash
# 运行配置相关测试
python -m pytest -m config -v

# 测试内容包括：
# - YAML配置解析
# - 环境变量替换
# - 模型过滤逻辑
# - 默认配置验证
```

**主要测试点：**
- ✅ YAML配置文件解析
- ✅ 环境变量占位符替换
- ✅ enabled状态过滤机制
- ✅ 默认模型配置验证

### 测试运行示例

```bash
# 运行所有新增的AI相关测试
python -m pytest -m "models or generation or streaming or ai_service or config" -v

# 运行特定功能的测试
python -m pytest tests/test_presentations.py::TestPresentationModels -v
python -m pytest tests/test_ai_service.py::TestPresentationAIService -v

# 运行集成测试和单元测试组合
python -m pytest -m "integration and models" -v  # AI模型集成测试
python -m pytest -m "unit and ai_service" -v     # AI服务单元测试
```

### 测试覆盖的新增接口

| 接口 | 方法 | 描述 | 测试类 |
|------|------|------|--------|
| `/presentations/models` | GET | 获取可用AI模型列表 | `TestPresentationModels` |
| `/presentations/generate` | POST | 创建AI生成任务（支持model_name） | `TestPresentationGeneration` |
| `/presentations/generate/status/{token}` | GET | 获取生成任务状态 | `TestPresentationGeneration` |
| `/presentations/generate/stream/{token}` | GET | 流式生成内容 | `TestPresentationStreaming` |

---

通过这种集成测试方法，我们确保了：
- 测试反映真实的用户场景
- 代码覆盖率高且有意义
- 测试稳定可靠，适合自动化
- AI功能的完整性和安全性
- 多模型支持的正确性
- 易于维护和扩展 