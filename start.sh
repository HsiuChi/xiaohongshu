#!/bin/bash

# 小红书运营数据监控产品启动脚本

set -e

echo "🚀 启动小红书运营数据监控产品..."

# 检查是否安装了必要的工具
check_requirements() {
    echo "📋 检查系统要求..."
    
    # 检查Node.js
    if ! command -v node &> /dev/null; then
        echo "❌ Node.js 未安装，请先安装 Node.js 16+"
        exit 1
    fi
    
    # 检查Python
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python3 未安装，请先安装 Python 3.8+"
        exit 1
    fi
    
    # 检查PostgreSQL
    if ! command -v psql &> /dev/null; then
        echo "❌ PostgreSQL 未安装，请先安装 PostgreSQL"
        exit 1
    fi
    
    # 检查Redis
    if ! command -v redis-cli &> /dev/null; then
        echo "❌ Redis 未安装，请先安装 Redis"
        exit 1
    fi
    
    echo "✅ 系统要求检查通过"
}

# 设置环境变量
setup_environment() {
    echo "🔧 设置环境变量..."
    
    if [ ! -f "xiaohongshu_monitor/.env" ]; then
        echo "📝 创建环境配置文件..."
        cp xiaohongshu_monitor/.env.example xiaohongshu_monitor/.env
        echo "⚠️  请编辑 xiaohongshu_monitor/.env 文件，配置数据库连接和API密钥"
        echo "⚠️  特别注意配置 OPENAI_API_KEY 以启用AI功能"
    fi
}

# 安装后端依赖
install_backend_deps() {
    echo "📦 安装后端依赖..."
    cd xiaohongshu_monitor
    
    # 创建虚拟环境
    if [ ! -d "venv" ]; then
        python3 -m venv venv
    fi
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 安装依赖
    pip install -r requirements.txt
    
    cd ..
    echo "✅ 后端依赖安装完成"
}

# 安装前端依赖
install_frontend_deps() {
    echo "📦 安装前端依赖..."
    
    # 检查是否已安装依赖
    if [ ! -d "node_modules" ]; then
        npm install
    fi
    
    echo "✅ 前端依赖安装完成"
}

# 初始化数据库
init_database() {
    echo "🗄️ 初始化数据库..."
    cd xiaohongshu_monitor
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 运行数据库迁移
    alembic upgrade head
    
    cd ..
    echo "✅ 数据库初始化完成"
}

# 启动Redis服务
start_redis() {
    echo "🔴 启动Redis服务..."
    
    # 检查Redis是否已经运行
    if ! redis-cli ping &> /dev/null; then
        echo "启动Redis服务器..."
        redis-server --daemonize yes
        sleep 2
        
        if redis-cli ping &> /dev/null; then
            echo "✅ Redis服务启动成功"
        else
            echo "❌ Redis服务启动失败"
            exit 1
        fi
    else
        echo "✅ Redis服务已运行"
    fi
}

# 启动后端服务
start_backend() {
    echo "🐍 启动后端服务..."
    cd xiaohongshu_monitor
    
    # 激活虚拟环境
    source venv/bin/activate
    
    # 启动FastAPI服务
    echo "启动FastAPI服务器在 http://localhost:8000"
    uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload &
    BACKEND_PID=$!
    
    cd ..
    
    # 等待后端启动
    echo "等待后端服务启动..."
    sleep 5
    
    # 检查后端是否启动成功
    if curl -s http://localhost:8000/health &> /dev/null; then
        echo "✅ 后端服务启动成功"
    else
        echo "❌ 后端服务启动失败"
        kill $BACKEND_PID 2>/dev/null || true
        exit 1
    fi
}

# 启动前端服务
start_frontend() {
    echo "⚛️ 启动前端服务..."
    
    # 启动Vite开发服务器
    echo "启动前端开发服务器在 http://localhost:3000"
    npm run dev &
    FRONTEND_PID=$!
    
    # 等待前端启动
    echo "等待前端服务启动..."
    sleep 10
    
    echo "✅ 前端服务启动成功"
}

# 显示启动信息
show_info() {
    echo ""
    echo "🎉 小红书运营数据监控产品启动完成！"
    echo ""
    echo "📱 前端地址: http://localhost:3000"
    echo "🔧 后端API: http://localhost:8000"
    echo "📚 API文档: http://localhost:8000/docs"
    echo ""
    echo "💡 使用提示:"
    echo "  - 首次使用请注册账号"
    echo "  - 配置OpenAI API Key以启用AI功能"
    echo "  - 添加小红书账号开始监控"
    echo ""
    echo "🛑 停止服务: Ctrl+C"
    echo ""
}

# 清理函数
cleanup() {
    echo ""
    echo "🛑 正在停止服务..."
    
    # 停止后端服务
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
        echo "✅ 后端服务已停止"
    fi
    
    # 停止前端服务
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
        echo "✅ 前端服务已停止"
    fi
    
    echo "👋 再见！"
    exit 0
}

# 设置信号处理
trap cleanup SIGINT SIGTERM

# 主函数
main() {
    check_requirements
    setup_environment
    install_backend_deps
    install_frontend_deps
    init_database
    start_redis
    start_backend
    start_frontend
    show_info
    
    # 保持脚本运行
    wait
}

# 解析命令行参数
case "${1:-}" in
    "install")
        echo "🔧 仅安装依赖..."
        check_requirements
        setup_environment
        install_backend_deps
        install_frontend_deps
        init_database
        echo "✅ 安装完成"
        ;;
    "backend")
        echo "🐍 仅启动后端..."
        start_redis
        start_backend
        echo "✅ 后端启动完成"
        wait
        ;;
    "frontend")
        echo "⚛️ 仅启动前端..."
        start_frontend
        echo "✅ 前端启动完成"
        wait
        ;;
    *)
        main
        ;;
esac
