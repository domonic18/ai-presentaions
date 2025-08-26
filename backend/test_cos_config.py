#!/usr/bin/env python3
"""
测试COS配置加载
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.append(str(project_root))

# 手动加载环境变量
env_file = Path(project_root) / "../config/.env.cos"
if env_file.exists():
    print(f"加载环境变量文件: {env_file}")
    with open(env_file, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            key, value = line.split("=", 1)
            os.environ[key] = value
            print(f"设置环境变量: {key}={value}")
else:
    print(f"环境变量文件不存在: {env_file}")

# 导入COS配置
try:
    from app.core.cos import cos_settings
    
    print("\nCOS配置验证:")
    print(f"Secret ID: {'已配置' if cos_settings.cos_secret_id else '未配置'}")
    print(f"Secret Key: {'已配置' if cos_settings.cos_secret_key else '未配置'}")
    print(f"Region: {cos_settings.cos_region}")
    print(f"Bucket: {cos_settings.cos_bucket}")
    print(f"配置验证结果: {cos_settings.validate_config()}")
    
    # 测试一些属性
    print("\nCOS端点和URL:")
    print(f"Endpoint: {cos_settings.endpoint}")
    print(f"Base URL: {cos_settings.base_url}")
    
    # 测试路径生成
    user_id = "test_user"
    date_str = "20240101"
    filename = "test.jpg"
    print("\n路径生成测试:")
    print(f"存储路径: {cos_settings.get_storage_path(user_id, date_str, filename)}")
    print(f"系统路径: {cos_settings.get_system_path('cache', filename)}")
    print(f"临时路径: {cos_settings.get_temp_path(filename)}")
    
except Exception as e:
    print(f"导入COS配置失败: {e}")
