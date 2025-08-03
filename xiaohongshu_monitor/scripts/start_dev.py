#!/usr/bin/env python3
"""
开发环境启动脚本
自动检查环境、初始化数据库、启动API服务
"""

import os
import sys
import subprocess
import time
import requests
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        return False
    print(f"✅ Python版本: {sys.version}")
    return True

def check_virtual_env():
    """检查虚拟环境"""
    if hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("✅ 虚拟环境已激活")
        return True
    else:
        print("⚠️ 建议在虚拟环境中运行")
        return True  # 不强制要求

def install_dependencies():
    """安装依赖"""
    try:
        print("📦 检查依赖...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True, capture_output=True)
        print("✅ 依赖检查完成")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖安装失败: {e}")
        return False

def init_database():
    """初始化数据库"""
    try:
        print("🗄️ 初始化数据库...")
        from scripts.init_db import main as init_db_main
        init_db_main()
        return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}")
        return False

def check_env_file():
    """检查环境配置文件"""
    env_file = project_root / ".env"
    if not env_file.exists():
        print("📝 创建环境配置文件...")
        example_file = project_root / ".env.example"
        if example_file.exists():
            import shutil
            shutil.copy(example_file, env_file)
            print("✅ 环境配置文件已创建")
        else:
            print("❌ 找不到.env.example文件")
            return False
    else:
        print("✅ 环境配置文件存在")
    return True

def start_api_server():
    """启动API服务器"""
    try:
        print("🚀 启动API服务器...")
        print("📍 API地址: http://localhost:8000")
        print("📚 API文档: http://localhost:8000/docs")
        print("🛑 按Ctrl+C停止服务")
        
        # 启动uvicorn服务器
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "api.main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload",
            "--log-level", "info"
        ], check=True)
        
    except KeyboardInterrupt:
        print("\n🛑 服务已停止")
    except subprocess.CalledProcessError as e:
        print(f"❌ API服务启动失败: {e}")
        return False
    return True

def health_check():
    """健康检查"""
    try:
        print("🔍 等待服务启动...")
        time.sleep(3)

        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ 服务健康检查通过")
            return True
        else:
            print(f"⚠️ 服务响应异常: {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"⚠️ 健康检查失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 启动小红书监控系统开发环境")
    print("=" * 50)
    
    # 检查环境
    if not check_python_version():
        sys.exit(1)
    
    check_virtual_env()
    
    if not check_env_file():
        sys.exit(1)
    
    # 安装依赖
    if not install_dependencies():
        print("⚠️ 依赖安装失败，尝试继续...")
    
    # 初始化数据库
    if not init_database():
        print("❌ 数据库初始化失败")
        sys.exit(1)
    
    print("\n🎉 环境准备完成！")
    print("=" * 50)
    
    # 启动API服务器
    start_api_server()

if __name__ == "__main__":
    main()
