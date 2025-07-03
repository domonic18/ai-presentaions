"""
测试数据库管理工具
用于创建、清理和管理测试数据库的辅助函数
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.db.database import Base


def create_test_database():
    """创建测试数据库"""
    # 连接到默认的postgres数据库来创建测试数据库
    conn_str = f"postgresql://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/postgres"
    
    try:
        conn = psycopg2.connect(conn_str)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # 检查测试数据库是否存在
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (settings.test_db_name,)
        )
        
        if not cursor.fetchone():
            # 创建测试数据库
            cursor.execute(f"CREATE DATABASE {settings.test_db_name}")
            print(f"✅ 测试数据库 '{settings.test_db_name}' 创建成功")
        else:
            print(f"📋 测试数据库 '{settings.test_db_name}' 已存在")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ 创建测试数据库失败: {e}")
        raise


def drop_test_database():
    """删除测试数据库"""
    conn_str = f"postgresql://{settings.db_user}:{settings.db_password}@{settings.db_host}:{settings.db_port}/postgres"
    
    try:
        conn = psycopg2.connect(conn_str)
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # 强制关闭到测试数据库的所有连接
        cursor.execute(f"""
            SELECT pg_terminate_backend(pid)
            FROM pg_stat_activity
            WHERE datname = '{settings.test_db_name}' AND pid <> pg_backend_pid()
        """)
        
        # 删除测试数据库
        cursor.execute(f"DROP DATABASE IF EXISTS {settings.test_db_name}")
        print(f"🗑️ 测试数据库 '{settings.test_db_name}' 删除成功")
        
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ 删除测试数据库失败: {e}")
        raise


def get_test_engine():
    """获取测试数据库引擎"""
    return create_engine(settings.test_database_url)


def setup_test_database():
    """设置测试数据库表结构"""
    try:
        engine = get_test_engine()
        
        # 导入所有模型确保它们被注册
        from app.models import user, base_document, presentation, custom_theme, favorite, generated_image
        
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        print("✅ 测试数据库表结构创建成功")
        
    except Exception as e:
        print(f"❌ 设置测试数据库失败: {e}")
        raise


def truncate_test_tables():
    """清空测试数据库表数据"""
    try:
        engine = get_test_engine()
        with engine.begin() as conn:
            # 按照依赖关系逆序删除数据 - 新的数据库结构
            # 删除依赖表数据
            conn.execute(text("TRUNCATE TABLE favorite_documents RESTART IDENTITY CASCADE"))
            conn.execute(text("TRUNCATE TABLE generated_images RESTART IDENTITY CASCADE"))
            conn.execute(text("TRUNCATE TABLE presentations RESTART IDENTITY CASCADE"))
            conn.execute(text("TRUNCATE TABLE base_documents RESTART IDENTITY CASCADE"))
            conn.execute(text("TRUNCATE TABLE custom_themes RESTART IDENTITY CASCADE"))
            conn.execute(text("TRUNCATE TABLE users RESTART IDENTITY CASCADE"))
            
        print("🧹 测试数据库表数据清理成功")
        
    except Exception as e:
        print(f"❌ 清理测试数据库失败: {e}")
        raise


def check_test_database():
    """检查测试数据库数据"""
    try:
        engine = get_test_engine()
        with engine.connect() as conn:
            # 检查用户表
            result = conn.execute(text("SELECT COUNT(*) FROM users"))
            user_count = result.scalar()
            print(f"📊 用户表记录数: {user_count}")
            
            if user_count > 0:
                result = conn.execute(text("SELECT id, email, full_name FROM users LIMIT 5"))
                users = result.fetchall()
                print("👥 用户列表:")
                for user in users:
                    print(f"  - {user[1]} ({user[2]}) - ID: {user[0]}")
            
            # 检查基础文档表
            result = conn.execute(text("SELECT COUNT(*) FROM base_documents"))
            base_doc_count = result.scalar()
            print(f"📊 基础文档表记录数: {base_doc_count}")
            
            # 检查演示文稿表
            result = conn.execute(text("SELECT COUNT(*) FROM presentations"))
            presentation_count = result.scalar()
            print(f"📊 演示文稿表记录数: {presentation_count}")
            
            # 检查自定义主题表
            result = conn.execute(text("SELECT COUNT(*) FROM custom_themes"))
            theme_count = result.scalar()
            print(f"📊 自定义主题表记录数: {theme_count}")
            
            # 检查收藏文档表
            result = conn.execute(text("SELECT COUNT(*) FROM favorite_documents"))
            favorite_count = result.scalar()
            print(f"📊 收藏文档表记录数: {favorite_count}")
            
            # 检查生成图片表
            result = conn.execute(text("SELECT COUNT(*) FROM generated_images"))
            image_count = result.scalar()
            print(f"📊 生成图片表记录数: {image_count}")
            
    except Exception as e:
        print(f"❌ 检查测试数据库失败: {e}")
        raise


def main():
    """主函数"""
    if len(sys.argv) != 2:
        print("Usage: python database_utils.py [create|drop|setup|truncate|check]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == "create":
        create_test_database()
        setup_test_database()
    elif command == "drop":
        drop_test_database()
    elif command == "setup":
        setup_test_database()
    elif command == "truncate":
        truncate_test_tables()
    elif command == "check":
        check_test_database()
    else:
        print("Invalid command. Use: create, drop, setup, truncate, or check")
        sys.exit(1)


if __name__ == "__main__":
    main()

