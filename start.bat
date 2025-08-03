@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo 🚀 启动小红书运营数据监控产品...

:: 检查系统要求
:check_requirements
echo 📋 检查系统要求...

:: 检查Node.js
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js 未安装，请先安装 Node.js 16+
    pause
    exit /b 1
)

:: 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python 未安装，请先安装 Python 3.8+
    pause
    exit /b 1
)

:: 检查PostgreSQL
psql --version >nul 2>&1
if errorlevel 1 (
    echo ❌ PostgreSQL 未安装，请先安装 PostgreSQL
    pause
    exit /b 1
)

:: 检查Redis
redis-cli --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Redis 未安装，请先安装 Redis
    pause
    exit /b 1
)

echo ✅ 系统要求检查通过

:: 设置环境变量
:setup_environment
echo 🔧 设置环境变量...

if not exist "xiaohongshu_monitor\.env" (
    echo 📝 创建环境配置文件...
    copy "xiaohongshu_monitor\.env.example" "xiaohongshu_monitor\.env"
    echo ⚠️  请编辑 xiaohongshu_monitor\.env 文件，配置数据库连接和API密钥
    echo ⚠️  特别注意配置 OPENAI_API_KEY 以启用AI功能
)

:: 安装后端依赖
:install_backend_deps
echo 📦 安装后端依赖...
cd xiaohongshu_monitor

:: 创建虚拟环境
if not exist "venv" (
    python -m venv venv
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 安装依赖
pip install -r requirements.txt

cd ..
echo ✅ 后端依赖安装完成

:: 安装前端依赖
:install_frontend_deps
echo 📦 安装前端依赖...

:: 检查是否已安装依赖
if not exist "node_modules" (
    npm install
)

echo ✅ 前端依赖安装完成

:: 初始化数据库
:init_database
echo 🗄️ 初始化数据库...
cd xiaohongshu_monitor

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 运行数据库迁移
alembic upgrade head

cd ..
echo ✅ 数据库初始化完成

:: 启动Redis服务
:start_redis
echo 🔴 启动Redis服务...

:: 检查Redis是否已经运行
redis-cli ping >nul 2>&1
if errorlevel 1 (
    echo 启动Redis服务器...
    start /b redis-server
    timeout /t 3 /nobreak >nul
    
    redis-cli ping >nul 2>&1
    if errorlevel 1 (
        echo ❌ Redis服务启动失败
        pause
        exit /b 1
    ) else (
        echo ✅ Redis服务启动成功
    )
) else (
    echo ✅ Redis服务已运行
)

:: 启动后端服务
:start_backend
echo 🐍 启动后端服务...
cd xiaohongshu_monitor

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 启动FastAPI服务
echo 启动FastAPI服务器在 http://localhost:8000
start /b uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

cd ..

:: 等待后端启动
echo 等待后端服务启动...
timeout /t 5 /nobreak >nul

:: 检查后端是否启动成功
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo ❌ 后端服务可能启动失败，请检查日志
) else (
    echo ✅ 后端服务启动成功
)

:: 启动前端服务
:start_frontend
echo ⚛️ 启动前端服务...

:: 启动Vite开发服务器
echo 启动前端开发服务器在 http://localhost:3000
start /b npm run dev

:: 等待前端启动
echo 等待前端服务启动...
timeout /t 10 /nobreak >nul

echo ✅ 前端服务启动成功

:: 显示启动信息
:show_info
echo.
echo 🎉 小红书运营数据监控产品启动完成！
echo.
echo 📱 前端地址: http://localhost:3000
echo 🔧 后端API: http://localhost:8000
echo 📚 API文档: http://localhost:8000/docs
echo.
echo 💡 使用提示:
echo   - 首次使用请注册账号
echo   - 配置OpenAI API Key以启用AI功能
echo   - 添加小红书账号开始监控
echo.
echo 🛑 停止服务: 关闭此窗口或按 Ctrl+C
echo.

:: 打开浏览器
start http://localhost:3000

:: 保持窗口打开
echo 按任意键退出...
pause >nul

:: 清理进程
taskkill /f /im uvicorn.exe >nul 2>&1
taskkill /f /im node.exe >nul 2>&1

echo 👋 再见！
