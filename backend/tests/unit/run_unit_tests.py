#!/usr/bin/env python3
"""
独立单元测试运行脚本
遵循项目测试规范：快速执行，无外部依赖（网络、数据库、AI API）
"""

import os
import sys
import pytest
import argparse
from typing import List, Optional

# 获取项目根目录
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 测试环境配置
TEST_ENV = {
    # 测试模式标记
    "TESTING": "true",
    "UNIT_TESTING": "true",
    
    # 禁用外部服务连接
    "DB_URL": "sqlite:///:memory:",
    "REDIS_URL": "",
    
    # Mock COS配置
    "COS_SECRET_ID": "test_secret_id",
    "COS_SECRET_KEY": "test_secret_key",
    "COS_BUCKET": "test-bucket",
    "COS_REGION": "test-region",
    
    # Mock OpenAI配置
    "OPENAI_API_KEY": "test-api-key",
    "OPENAI_API_BASE": "http://localhost:8080",
    
    # Mock其他AI服务配置
    "AI_SERVICE_ENABLED": "false",
    "MLFLOW_TRACKING_URI": "",
    
    # 测试输出配置
    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "true"
}

def setup_test_environment():
    """设置测试环境变量"""
    # 添加项目根目录到 Python 路径
    if PROJECT_ROOT not in sys.path:
        sys.path.insert(0, PROJECT_ROOT)
    
    # 设置环境变量
    for key, value in TEST_ENV.items():
        os.environ[key] = value

def get_test_args(pattern: Optional[str] = None) -> List[str]:
    """构建pytest参数"""
    args = [
        # 测试目录
        "tests/unit/" if not pattern else f"tests/unit/{pattern}",
        
        # 只运行标记为unit的测试
        "-m", "unit",
        
        # 使用单元测试配置文件
        "-c", "tests/unit/pytest.ini",
        
        # 测试执行配置
        "--maxfail=10",  # 最多允许10个失败
        "-x",  # 第一个失败后停止
        "-v",  # 详细输出
        "--tb=short",  # 简短的错误回溯
        
        # 禁用警告
        "-p", "no:warnings",
        
        # 显示最慢的测试
        "--durations=5"
    ]
    
    return args

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="运行单元测试")
    parser.add_argument(
        "-p", "--pattern",
        help="测试文件匹配模式 (例如: test_cos_storage.py)",
        type=str,
        default=None
    )
    parser.add_argument(
        "--pdb",
        help="在失败时启动pdb调试器",
        action="store_true"
    )
    parser.add_argument(
        "--cov",
        help="启用覆盖率报告",
        action="store_true"
    )
    return parser.parse_args()

def main():
    """运行单元测试"""
    # 解析命令行参数
    args = parse_arguments()
    
    # 设置测试环境
    setup_test_environment()
    
    print("\n🚀 开始单元测试 (无外部依赖)")
    print("🔧 环境模式: 单元测试模式")
    
    # 构建测试参数
    test_args = get_test_args(args.pattern)
    
    # 添加可选参数
    if args.pdb:
        test_args.append("--pdb")
    
    if args.cov:
        test_args.extend([
            "--cov=app",
            "--cov-report=term-missing",
            "--cov-report=html:reports/coverage"
        ])
    
    # 运行测试
    exit_code = pytest.main(test_args)
    
    # 输出结果
    status = "✅ 成功" if exit_code == 0 else "❌ 失败"
    print(f"\n{status} 单元测试完成，退出状态: {exit_code}")
    
    if args.cov:
        print("\n📊 覆盖率报告已生成: reports/coverage/index.html")
    
    return exit_code


if __name__ == "__main__":
    sys.exit(main())