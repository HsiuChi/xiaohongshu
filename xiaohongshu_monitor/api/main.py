import time
from fastapi import FastAPI, Request, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.orm import Session
import uvicorn
import logging

from api.database import get_db_session
from api.models import APILog, User, UsageQuota
from api.config import settings
from api.routers import auth, accounts, keywords, dashboard
from api.schemas import UserCreate, StandardResponse
from api.auth import get_password_hash
from datetime import datetime

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)

# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    description="小红书数据监控服务API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# 首先添加CORS中间件 - 必须是第一个中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://127.0.0.1:3002",
        "http://127.0.0.1:3003"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    # 记录请求开始时间
    start_time = time.time()
    
    # 处理请求
    response = await call_next(request)
    
    # 计算处理时间
    process_time = (time.time() - start_time) * 1000
    
    # 获取用户ID（如果已认证）
    user_id = getattr(request.state, "user_id", None)
    
    # 尝试将请求日志存入数据库
    try:
        # 只记录API请求，不记录静态资源请求
        if "/api/" in request.url.path:
            db = next(get_db_session())
            
            log_entry = APILog(
                user_id=user_id,
                endpoint=request.url.path,
                method=request.method,
                status_code=response.status_code,
                response_time=process_time,
                ip_address=request.client.host if request.client else None
            )
            
            db.add(log_entry)
            db.commit()
    except Exception as e:
        logging.error(f"记录请求日志失败: {str(e)}")
    
    # 在响应头中添加处理时间
    response.headers["X-Process-Time"] = str(process_time)
    
    return response

# 验证错误处理
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logging.error(f"验证错误: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"status": "error", "message": "数据验证失败", "detail": exc.errors()}
    )

# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    import traceback
    error_detail = traceback.format_exc()
    print(f"=== 全局异常 ===")
    print(f"异常: {str(exc)}")
    print(f"详情: {error_detail}")
    print(f"=== 异常结束 ===")
    logging.error(f"全局异常: {str(exc)}")
    logging.error(f"异常详情: {error_detail}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"status": "error", "message": "服务器内部错误", "detail": str(exc) if settings.DEBUG else None}
    )

# 删除重复的测试路由

# 移除重复的注册路由，使用auth.py中的原始路由

# 添加测试路由
@app.get("/api/v1/test")
async def test_route():
    return {"status": "success", "message": "测试路由正常工作"}

@app.get("/api/v1/dashboard/overview")
async def test_dashboard():
    return {
        "status": "success",
        "message": "获取仪表盘数据成功",
        "data": {
            "total_accounts": 5,
            "total_keywords": 12,
            "total_views": 125680,
            "avg_engagement_rate": 4.2
        }
    }

@app.get("/api/v1/accounts")
async def test_accounts():
    return {
        "status": "success",
        "message": "获取账号列表成功",
        "data": [
            {
                "account_id": "acc_001",
                "nickname": "美妆达人小王",
                "follower_count": 85000,
                "engagement_rate": 8.5
            }
        ]
    }

# 注册路由
print("正在注册路由...")
app.include_router(auth.router, prefix="/api/v1")
print("Auth路由注册完成")
app.include_router(accounts.router, prefix="/api/v1")
app.include_router(keywords.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")
print("所有路由注册完成")

# 移除全局OPTIONS处理器，让CORS中间件处理
# @app.options("/{full_path:path}")
# async def options_handler(request: Request, full_path: str):
#     print(f"=== OPTIONS请求 ===")
#     print(f"路径: {full_path}")
#     print(f"Origin: {request.headers.get('origin')}")
#     print(f"所有头信息: {dict(request.headers)}")
#     print(f"=== OPTIONS结束 ===")
#     return {"message": "OK"}

# 根路由
@app.get("/", tags=["root"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "running",
        "docs_url": "/docs"
    }

# 测试路由
@app.get("/test-main")
async def test_main():
    print("=== 主测试路由被调用 ===")
    return {"message": "主测试路由工作正常"}

# 健康检查
@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        workers=1
    ) 