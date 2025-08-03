@echo off
chcp 65001 >nul
echo 🚀 启动小红书监控系统开发环境
echo ================================================

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    pause
    exit /b 1
)

:: 激活虚拟环境（如果存在）
if exist "venv\Scripts\activate.bat" (
    echo 🔧 激活虚拟环境...
    call venv\Scripts\activate.bat
)

:: 启动开发服务器
echo 🚀 启动开发服务器...
python scripts\start_dev.py

pause
