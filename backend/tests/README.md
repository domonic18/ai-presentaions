# AI幻灯片助手 - 测试框架指南

## 概述

本项目采用**分层测试架构**，包括单元测试和集成测试，确保代码质量和系统稳定性。单元测试快速执行且无外部依赖，集成测试验证真实业务流程。

## 测试架构

### 1. 测试分层
- **单元测试** (`tests/unit/`)：快速执行，无外部依赖，适合CI一级流水线
- **集成测试** (`tests/interface/`)：真实HTTP请求，测试完整业务流程
- **AI集成测试**：涉及实际大模型交互的端到端测试

### 2. 测试特点

#### 单元测试特点
- ✅ **无外部依赖**：不依赖网络、数据库、AI API
- ✅ **快速执行**：毫秒级响应，适合频繁运行
- ✅ **Mock机制**：使用统一的Mock工具库
- ✅ **配置隔离**：独立的环境变量和配置

#### 集成测试特点
- ✅ **真实HTTP请求**：通过requests库向真实服务发送请求
- ✅ **完整业务流程**：测试端到端的用户场景
- ✅ **数据库清理**：每个测试前后自动清理数据
- ✅ **环境隔离**：使用独立的测试数据库

## 测试目录结构

```
backend/tests/
├── utils/                        # 统一的测试工具库
│   ├── mock_utils.py            # Mock工具和装饰器
│   ├── test_data_utils.py       # 测试数据生成和验证工具
│   └── database_utils.py        # 数据库工具（集成测试用）
│
├── unit/                         # 单元测试 - 快速、无外部依赖
│   ├── conftest.py              # 单元测试配置
│   ├── pytest.ini              # pytest配置
│   ├── run_unit_tests.py        # 单元测试运行脚本
│   ├── test_cos_storage.py      # COS存储服务测试
│   ├── test_document_service.py # 文档服务测试
│   └── test_*.py                # 其他单元测试
│
├── interface/                    # 接口集成测试
│   ├── test_auth.py             # 认证接口测试
│   ├── test_basic.py            # 基础接口测试
│   ├── test_generation.py       # 生成接口测试
│   ├── test_models.py           # 模型管理接口测试
│   ├── test_outline_generation.py # 大纲生成接口测试
│   ├── test_streaming.py        # 流式接口测试
│   └── test_ai_integration_*.py # AI集成测试文件
│
├── conftest.py                   # 集成测试配置和fixtures
├── pytest.ini                   # 主pytest配置
└── README.md                     # 本文档
```

## 单元测试维护指南

### 1. 创建新的单元测试

#### 文件位置和命名
```bash
# 在 tests/unit/ 目录下创建
tests/unit/test_[模块名].py

# 示例
tests/unit/test_user_service.py
tests/unit/test_presentation_service.py
```

#### 测试类结构
```python
"""
[模块名]单元测试
遵循项目测试规范：快速执行，无外部依赖
"""

import pytest
from unittest.mock import MagicMock, patch

from app.services.[模块名].[服务名] import [服务类]
from tests.utils.mock_utils import mock_config, MockBuilder

@pytest.mark.unit
@pytest.mark.[功能标记]
class Test[服务类]:
    """[服务类]单元测试类"""
    
    @patch("app.core.config.settings")
    def test_[测试方法名](self, mock_settings):
        """测试[功能描述]"""
        # 设置mock配置
        mock_settings.[配置项] = "test_value"
        
        # 创建服务实例
        service = [服务类]()
        
        # 执行测试
        result = service.[方法名]()
        
        # 验证结果
        assert result is not None
```

#### 必需的测试标记
```python
@pytest.mark.unit                    # 标记为单元测试
@pytest.mark.[功能模块]             # 功能模块标记
```

### 2. 使用Mock工具

#### 配置Mock
```python
from tests.utils.mock_utils import mock_config

TEST_CONFIG = {
    "service": {
        "api_key": "test_key",
        "endpoint": "http://test.com"
    }
}

@mock_config(TEST_CONFIG)
def test_service_config(self, mock_settings):
    # mock_settings 包含测试配置
    pass
```

#### 依赖Mock
```python
from tests.utils.mock_utils import mock_dependency

@mock_dependency("app.services.external.get_external_service")
def test_external_service(self, mock_service):
    # mock_service 是模拟的外部服务
    pass
```

#### 使用MockBuilder
```python
from tests.utils.mock_utils import MockBuilder

# 创建存储服务mock
mock_storage = MockBuilder.create_mock_storage()

# 创建数据库仓库mock
mock_repo = MockBuilder.create_mock_repository()

# 创建通用服务mock
mock_service = MockBuilder.create_mock_service("UserService")
```

### 3. 测试数据生成

#### 使用TestDataGenerator
```python
from tests.utils.test_data_utils import TestDataGenerator

# 生成用户测试数据
user_data = TestDataGenerator.generate_user_data(
    email="test@example.com",
    name="测试用户"
)

# 生成演示文稿测试数据
presentation_data = TestDataGenerator.generate_presentation_data(
    title="测试演示文稿",
    user_id="test-user-id"
)
```

#### 使用TestDataValidator
```python
from tests.utils.test_data_utils import TestDataValidator

# 验证数据结构
assert TestDataValidator.validate_user_data(user_data)
assert TestDataValidator.validate_presentation_data(presentation_data)
```

## 单元测试运行方式

### 1. 使用专用运行脚本（推荐）

```bash
# 运行所有单元测试
python tests/unit/run_unit_tests.py

# 运行特定测试文件
python tests/unit/run_unit_tests.py -p test_cos_storage.py

# 生成覆盖率报告
python tests/unit/run_unit_tests.py --cov

# 调试模式（失败时启动pdb）
python tests/unit/run_unit_tests.py --pdb
```

### 2. 直接使用pytest

```bash
# 运行所有单元测试
pytest tests/unit/ -m unit

# 运行特定功能模块测试
pytest tests/unit/ -m cos_storage
pytest tests/unit/ -m image_service

# 运行特定测试文件
pytest tests/unit/test_cos_storage.py

# 详细输出
pytest tests/unit/ -v
```

### 3. 环境变量配置

运行脚本自动设置以下环境变量：
```bash
TESTING=true                    # 测试模式
UNIT_TESTING=true              # 单元测试模式
DB_URL=sqlite:///:memory:      # 内存数据库
REDIS_URL=                     # 禁用Redis
COS_SECRET_ID=test_secret_id   # Mock COS配置
COS_SECRET_KEY=test_secret_key
COS_BUCKET=test-bucket
COS_REGION=test-region
```

## 测试标记系统

### 1. 核心标记分类
```python
@pytest.mark.unit              # 单元测试 - 快速执行，无外部依赖
@pytest.mark.integration       # 集成测试 - 测试组件间交互
@pytest.mark.ai_interaction    # AI交互测试 - 涉及实际大模型调用
```

### 2. 功能模块标记
```python
@pytest.mark.auth              # 认证相关测试
@pytest.mark.outline           # 大纲生成相关测试
@pytest.mark.image_generation  # 图像生成相关测试
@pytest.mark.image_storage     # 图片存储相关测试
@pytest.mark.image_service     # 图片服务相关测试
@pytest.mark.cos_storage       # COS存储相关测试
@pytest.mark.documents         # 文档管理相关测试
@pytest.mark.favorites         # 收藏功能相关测试
@pytest.mark.presentations     # 演示文稿相关测试
@pytest.mark.slides            # 幻灯片相关测试
```

### 3. 特殊标记
```python
@pytest.mark.asyncio           # 异步测试
@pytest.mark.slow              # 执行时间较长的测试（>10秒）
@pytest.mark.performance       # 性能测试
@pytest.mark.openai            # 需要OpenAI API的测试
@pytest.mark.mock              # 使用mock的测试
@pytest.mark.config            # 配置相关测试
```

## 集成测试运行方式

### 1. 环境准备
```bash
# 启动测试环境
docker-compose -f docker-compose-test.yml up -d

# 等待服务启动
sleep 30
```

### 2. 运行测试
```bash
# 运行所有集成测试
pytest tests/interface/ -m integration

# 运行不含AI交互的测试
pytest tests/interface/ -m "integration and not ai_interaction"

# 运行AI集成测试
pytest tests/interface/ -m ai_interaction

# 运行特定模块测试
pytest tests/interface/ -m auth
pytest tests/interface/ -m outline
```

## 最佳实践

### 1. 单元测试原则
- **单一职责**：每个测试只验证一个功能点
- **无外部依赖**：不依赖网络、数据库、外部服务
- **快速执行**：单个测试应在毫秒级完成
- **可重复**：测试结果应稳定一致

### 2. Mock使用原则
- **配置Mock**：使用 `mock_config` 装饰器Mock配置
- **依赖Mock**：使用 `mock_dependency` 装饰器Mock外部依赖
- **数据Mock**：使用 `MockBuilder` 创建标准Mock对象
- **最小Mock**：只Mock必要的部分，保持测试的真实性

### 3. 测试数据管理
- **动态生成**：使用 `TestDataGenerator` 生成测试数据
- **数据验证**：使用 `TestDataValidator` 验证数据结构
- **数据隔离**：每个测试使用独立的测试数据
- **清理机制**：测试完成后自动清理数据

### 4. 测试组织
- **按功能分组**：相关测试放在同一个测试类中
- **命名规范**：测试方法名清晰描述测试内容
- **文档注释**：每个测试都有清晰的文档字符串
- **错误处理**：测试异常情况的处理逻辑

## 故障排除

### 1. 单元测试问题

#### 导入错误
```bash
# 确保在backend目录下运行
cd backend
python tests/unit/run_unit_tests.py
```

#### Mock不生效
```python
# 检查patch路径是否正确
@patch("app.services.storage.cos_storage.CosS3Client")  # 正确
@patch("app.services.storage.cos_storage.CosS3Client")  # 错误
```

#### 配置问题
```python
# 确保环境变量设置正确
os.environ["TESTING"] = "true"
os.environ["UNIT_TESTING"] = "true"
```

### 2. 集成测试问题

#### 服务连接失败
```bash
# 检查测试服务是否启动
curl http://localhost:8080/health

# 检查数据库连接
docker ps | grep postgres
```

#### 数据库问题
```bash
# 清理测试数据库
docker-compose -f docker-compose-test.yml down -v
docker-compose -f docker-compose-test.yml up -d
```

### 3. 常见错误

#### 异步测试被跳过
```bash
# 安装pytest-asyncio插件
pip install pytest-asyncio

# 确保pytest.ini中配置正确
asyncio_mode = auto
```

#### 测试标记未定义
```python
# 在pytest.ini中添加标记定义
markers = 
    new_marker: 新标记的描述
```

## 持续集成

### 1. CI流水线配置
```yaml
# .github/workflows/test.yml
- name: 运行单元测试
  run: |
    cd backend
    python tests/unit/run_unit_tests.py --cov

- name: 运行集成测试
  run: |
    cd backend
    docker-compose -f docker-compose-test.yml up -d
    sleep 30
    pytest tests/interface/ -m "integration and not ai_interaction"
```

### 2. 测试覆盖率
```bash
# 生成覆盖率报告
python tests/unit/run_unit_tests.py --cov

# 查看HTML报告
open reports/coverage/index.html
```

## 总结

本测试框架提供了完整的测试解决方案：

1. **单元测试**：快速、可靠、无外部依赖，适合CI一级流水线
2. **集成测试**：真实、完整、端到端验证，适合系统级测试
3. **工具库**：统一的Mock工具、数据生成器、验证器等
4. **运行脚本**：便捷的测试执行和配置管理
5. **最佳实践**：清晰的指导原则和故障排除指南

通过遵循这些规范，您可以构建高质量、可维护的测试套件，确保代码质量和系统稳定性。
