#!/usr/bin/env python3
"""
测试运行脚本
用于运行AI幻灯片助手的集成测试
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from tests.unit.test_database import create_test_database, setup_test_database, truncate_test_tables


def check_server_running(url: str = "http://localhost:8000", timeout: int = 5) -> bool:
    """检查服务器是否运行"""
    try:
        response = requests.get(f"{url}/health", timeout=timeout)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False


def setup_test_environment():
    """设置测试环境"""
    print("🔧 设置测试环境...")
    
    # 设置环境变量
    os.environ["DB_NAME"] = "ai_ppt_test_db"
    
    try:
        # 创建并设置测试数据库
        create_test_database()
        setup_test_database()
        print("✅ 测试数据库设置完成")
        
        # 清理测试数据
        truncate_test_tables()
        print("✅ 测试数据清理完成")
        
    except Exception as e:
        print(f"❌ 测试环境设置失败: {e}")
        return False
    
    return True


def run_tests(test_file: str = None, verbose: bool = True, markers: str = None):
    """运行测试"""
    if not check_server_running():
        print("❌ 后端服务未运行！")
        print("请先启动后端服务：")
        print("  cd backend")
        print("  python main.py")
        return False
    
    print("✅ 后端服务运行正常")
    
    # 构建pytest命令
    cmd = ["python", "-m", "pytest"]
    
    if verbose:
        cmd.extend(["-v", "--tb=short"])
    
    if markers:
        cmd.extend(["-m", markers])
    
    if test_file:
        cmd.append(f"tests/{test_file}")
    else:
        cmd.append("tests/")
    
    # 添加其他有用的选项
    cmd.extend([
        "--color=yes",
        "--durations=10",  # 显示最慢的10个测试
        "-x",  # 遇到第一个失败就停止
    ])
    
    print(f"🚀 运行测试命令: {' '.join(cmd)}")
    print("-" * 60)
    
    try:
        # 运行测试
        result = subprocess.run(cmd, cwd=project_root)
        return result.returncode == 0
    except KeyboardInterrupt:
        print("\n⚠️ 测试被用户中断")
        return False
    except Exception as e:
        print(f"❌ 运行测试时出错: {e}")
        return False


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="运行AI幻灯片助手集成测试")
    parser.add_argument(
        "--file", "-f",
        help="指定测试文件 (例如: test_auth.py)",
        default=None
    )
    parser.add_argument(
        "--setup", "-s",
        action="store_true",
        help="只设置测试环境，不运行测试"
    )
    parser.add_argument(
        "--markers", "-m",
        help="运行特定标记的测试 (例如: auth, integration)",
        default=None
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="安静模式，减少输出"
    )
    
    args = parser.parse_args()
    
    print("🎯 AI幻灯片助手 - 集成测试运行器")
    print("=" * 50)
    
    # 设置测试环境
    if not setup_test_environment():
        sys.exit(1)
    
    if args.setup:
        print("✅ 测试环境设置完成")
        return
    
    # 运行测试
    success = run_tests(
        test_file=args.file,
        verbose=not args.quiet,
        markers=args.markers
    )
    
    if success:
        print("\n🎉 所有测试通过！")
    else:
        print("\n❌ 测试失败")
        sys.exit(1)


if __name__ == "__main__":
    main() 