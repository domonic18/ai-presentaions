#!/usr/bin/env python3
"""
测试运行脚本
提供不同类型测试的便捷运行方式，适配CI/CD流水线使用
"""

import os
import sys
import subprocess
import argparse
from typing import List, Optional


def run_command(cmd: List[str], description: str) -> int:
    """运行命令并返回退出码"""
    print(f"\n{'='*60}")
    print(f"运行: {description}")
    print(f"命令: {' '.join(cmd)}")
    print(f"{'='*60}")
    
    # 从项目根目录运行，确保能找到pyproject.toml配置
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    result = subprocess.run(cmd, cwd=project_root)
    
    if result.returncode == 0:
        print(f"✅ {description} - 成功")
    else:
        print(f"❌ {description} - 失败 (退出码: {result.returncode})")
    
    return result.returncode


def run_unit_tests() -> int:
    """运行单元测试 - 快速、适合CI一级流水线"""
    cmd = [
        "python", "-m", "pytest",
        "tests/unit/",
        "-m", "unit",
        "--maxfail=10",
        "-x"  # 遇到第一个失败就停止
    ]
    return run_command(cmd, "单元测试")


def run_interface_tests() -> int:
    """运行接口集成测试 - 不含AI交互"""
    cmd = [
        "python", "-m", "pytest", 
        "tests/interface/",
        "-m", "integration and not ai_interaction",
        "--maxfail=5"
    ]
    return run_command(cmd, "接口集成测试（不含AI交互）")


def run_ai_integration_tests() -> int:
    """运行AI集成测试 - 含实际大模型交互，适合CI二级流水线"""
    cmd = [
        "python", "-m", "pytest",
        "tests/interface/",
        "-m", "ai_interaction",
        "--maxfail=3",
        "-v"
    ]
    return run_command(cmd, "AI集成测试（含大模型交互）")


def run_all_fast_tests() -> int:
    """运行所有快速测试 - 单元测试 + 接口测试（不含AI交互）"""
    unit_result = run_unit_tests()
    if unit_result != 0:
        return unit_result
    
    interface_result = run_interface_tests()
    return interface_result


def run_all_tests() -> int:
    """运行所有测试"""
    fast_result = run_all_fast_tests()
    if fast_result != 0:
        return fast_result
    
    ai_result = run_ai_integration_tests()
    return ai_result


def run_specific_module(module: str) -> int:
    """运行特定模块的测试"""
    cmd = [
        "python", "-m", "pytest",
        f"tests/",
        "-m", module,
        "-v"
    ]
    return run_command(cmd, f"模块测试: {module}")


def run_cos_storage_tests() -> int:
    """运行COS存储相关测试"""
    cmd = [
        "python", "-m", "pytest",
        "tests/",
        "-m", "cos_storage",
        "-v"
    ]
    return run_command(cmd, "COS存储测试")


def run_coverage_tests() -> int:
    """运行测试并生成覆盖率报告"""
    cmd = [
        "python", "-m", "pytest",
        "tests/unit/",
        "--cov=app",
        "--cov-report=html",
        "--cov-report=term-missing",
        "--cov-fail-under=80"
    ]
    return run_command(cmd, "覆盖率测试")


def main():
    parser = argparse.ArgumentParser(
        description="测试运行脚本",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python scripts/run_tests.py unit              # 运行单元测试
  python scripts/run_tests.py interface         # 运行接口测试
  python scripts/run_tests.py ai                # 运行AI集成测试
  python scripts/run_tests.py fast              # 运行所有快速测试
  python scripts/run_tests.py all               # 运行所有测试
  python scripts/run_tests.py module auth       # 运行认证模块测试
  python scripts/run_tests.py coverage          # 运行覆盖率测试
  python scripts/run_tests.py cos_storage       # 运行COS存储测试
        """
    )
    
    parser.add_argument(
        "test_type",
        choices=[
            "unit", "interface", "ai", "fast", "all", 
            "module", "coverage", "cos_storage"
        ],
        help="测试类型"
    )
    
    parser.add_argument(
        "module_name",
        nargs="?",
        help="模块名称（仅在test_type为module时使用）"
    )
    
    parser.add_argument(
        "--cos-storage",
        action="store_true",
        help="运行COS存储测试"
    )
    
    args = parser.parse_args()
    
    # 确保在正确的目录中运行
    script_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(script_dir, "..")
    os.chdir(backend_dir)
    
    print(f"当前工作目录: {os.getcwd()}")
    
    # 根据参数运行相应的测试
    if args.test_type == "unit":
        return run_unit_tests()
    elif args.test_type == "interface":
        return run_interface_tests()
    elif args.test_type == "ai":
        return run_ai_integration_tests()
    elif args.test_type == "fast":
        return run_all_fast_tests()
    elif args.test_type == "all":
        return run_all_tests()
    elif args.test_type == "module":
        if not args.module_name:
            print("错误: 运行模块测试时必须指定模块名称")
            return 1
        return run_specific_module(args.module_name)
    elif args.test_type == "coverage":
        return run_coverage_tests()
    elif args.test_type == "cos_storage":
        return run_cos_storage_tests()
    else:
        print(f"未知的测试类型: {args.test_type}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code) 