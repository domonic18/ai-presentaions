"""
单元测试配置文件
专门用于单元测试的配置和fixtures，不依赖外部服务
"""

import os
import pytest

# 强制使用测试模式
os.environ["TESTING"] = "true"
os.environ["UNIT_TESTING"] = "true"

# 测试标记配置
def pytest_configure(config):
    """配置pytest标记"""
    config.addinivalue_line("markers", "unit: 单元测试")
    config.addinivalue_line("markers", "cos_storage: COS存储相关测试")
    config.addinivalue_line("markers", "config: 配置相关测试")
    config.addinivalue_line("markers", "mock: 使用mock的测试")

def pytest_collection_modifyitems(items):
    """自动添加unit标记到所有单元测试"""
    for item in items:
        if "unit" not in item.keywords:
            item.add_marker(pytest.mark.unit)