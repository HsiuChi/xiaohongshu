from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# 创建FastAPI应用
app = FastAPI(
    title="小红书监控系统API",
    description="简化版API，无需认证",
    version="1.0.0"
)

# 添加CORS中间件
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

# 仪表板API
@app.get("/api/v1/dashboard/overview")
async def get_dashboard_overview():
    return {
        "status": "success",
        "message": "获取仪表盘数据成功",
        "data": {
            "total_accounts": 5,
            "total_keywords": 12,
            "total_views": 125680,
            "avg_engagement_rate": 4.2,
            "recent_notes_count": 28,
            "viral_notes_count": 3,
            "user_actions_count": 15,
            "growth_rate": 12.5,
            "trending_keywords": ["美妆", "护肤", "穿搭"],
            "top_performing_accounts": [
                {"nickname": "美妆达人小王", "engagement_rate": 8.5},
                {"nickname": "时尚博主Lisa", "engagement_rate": 7.2}
            ]
        }
    }

@app.get("/api/v1/dashboard/recommendations")
async def get_recommendations():
    return {
        "status": "success",
        "message": "获取推荐成功",
        "data": {
            "content_suggestions": [
                {"title": "秋季护肤指南", "category": "美妆", "trend_score": 85},
                {"title": "时尚穿搭技巧", "category": "时尚", "trend_score": 78},
                {"title": "美食制作教程", "category": "美食", "trend_score": 72}
            ],
            "trending_topics": ["护肤", "穿搭", "美食"],
            "recommended_accounts": [
                {"nickname": "美妆博主小美", "follower_count": 50000},
                {"nickname": "时尚达人Anna", "follower_count": 35000}
            ]
        }
    }

# 账号API
@app.get("/api/v1/accounts")
async def get_accounts():
    return {
        "status": "success",
        "message": "获取账号列表成功",
        "data": [
            {
                "account_id": "acc_001",
                "nickname": "美妆达人小王",
                "follower_count": 85000,
                "engagement_rate": 8.5,
                "last_crawl_at": "2024-01-15T10:30:00Z",
                "status": "active",
                "notes_count": 128,
                "total_likes": 450000
            },
            {
                "account_id": "acc_002", 
                "nickname": "时尚博主Lisa",
                "follower_count": 72000,
                "engagement_rate": 7.2,
                "last_crawl_at": "2024-01-15T09:15:00Z",
                "status": "active",
                "notes_count": 95,
                "total_likes": 320000
            },
            {
                "account_id": "acc_003",
                "nickname": "生活记录者",
                "follower_count": 45000,
                "engagement_rate": 6.8,
                "last_crawl_at": "2024-01-15T08:45:00Z", 
                "status": "active",
                "notes_count": 67,
                "total_likes": 180000
            }
        ]
    }

@app.get("/api/v1/accounts/{account_id}")
async def get_account_detail(account_id: str):
    # 模拟账号详情数据
    account_details = {
        "acc_001": {
            "account_id": "acc_001",
            "nickname": "美妆达人小王",
            "follower_count": 85000,
            "following_count": 1200,
            "engagement_rate": 8.5,
            "last_crawl_at": "2024-01-15T10:30:00Z",
            "status": "active",
            "notes_count": 128,
            "total_likes": 450000,
            "avatar_url": "https://example.com/avatar1.jpg",
            "description": "专业美妆博主，分享护肤心得",
            "tags": ["美妆", "护肤", "化妆技巧"]
        },
        "acc_002": {
            "account_id": "acc_002",
            "nickname": "时尚博主Lisa",
            "follower_count": 72000,
            "following_count": 800,
            "engagement_rate": 7.2,
            "last_crawl_at": "2024-01-15T09:15:00Z",
            "status": "active",
            "notes_count": 95,
            "total_likes": 320000,
            "avatar_url": "https://example.com/avatar2.jpg",
            "description": "时尚穿搭达人，每日穿搭分享",
            "tags": ["时尚", "穿搭", "搭配"]
        },
        "acc_003": {
            "account_id": "acc_003",
            "nickname": "生活记录者",
            "follower_count": 45000,
            "following_count": 600,
            "engagement_rate": 6.8,
            "last_crawl_at": "2024-01-15T08:45:00Z",
            "status": "active",
            "notes_count": 67,
            "total_likes": 180000,
            "avatar_url": "https://example.com/avatar3.jpg",
            "description": "记录美好生活，分享日常点滴",
            "tags": ["生活", "日常", "美食"]
        }
    }

    if account_id in account_details:
        return {
            "status": "success",
            "message": "获取账号详情成功",
            "data": account_details[account_id]
        }
    else:
        return {
            "status": "error",
            "message": "账号不存在",
            "data": None
        }

@app.post("/api/v1/accounts")
async def add_account():
    return {
        "status": "success",
        "message": "账号添加成功",
        "data": {
            "account_id": "acc_004",
            "nickname": "新添加的账号"
        }
    }

# 关键词API
@app.get("/api/v1/keywords")
async def get_keywords():
    return {
        "status": "success",
        "message": "获取关键词列表成功",
        "data": [
            {
                "id": 1,
                "keyword_id": "kw_001",
                "keyword": "美妆",
                "heat_score": 85,
                "trend_score": 85,
                "trend_direction": "up",
                "notes_count": 1250,
                "avg_engagement": 6.8,
                "created_at": "2024-01-10T10:00:00Z",
                "updated_at": "2024-01-15T10:00:00Z"
            },
            {
                "id": 2,
                "keyword_id": "kw_002",
                "keyword": "护肤",
                "heat_score": 78,
                "trend_score": 78,
                "trend_direction": "up",
                "notes_count": 980,
                "avg_engagement": 7.2,
                "created_at": "2024-01-11T10:00:00Z",
                "updated_at": "2024-01-15T11:00:00Z"
            },
            {
                "id": 3,
                "keyword_id": "kw_003",
                "keyword": "穿搭",
                "heat_score": 72,
                "trend_score": 72,
                "trend_direction": "stable",
                "notes_count": 1100,
                "avg_engagement": 5.9,
                "created_at": "2024-01-12T10:00:00Z",
                "updated_at": "2024-01-15T12:00:00Z"
            },
            {
                "id": 4,
                "keyword_id": "kw_004",
                "keyword": "美食",
                "heat_score": 68,
                "trend_score": 68,
                "trend_direction": "up",
                "notes_count": 890,
                "avg_engagement": 6.5,
                "created_at": "2024-01-13T10:00:00Z",
                "updated_at": "2024-01-15T13:00:00Z"
            }
        ]
    }

@app.post("/api/v1/keywords")
async def add_keyword():
    return {
        "status": "success",
        "message": "关键词添加成功",
        "data": {
            "keyword_id": "kw_004",
            "keyword": "新关键词"
        }
    }

# 认证API (模拟)
@app.post("/api/v1/auth/register")
async def register():
    return {
        "status": "success",
        "message": "用户注册成功",
        "data": {
            "id": 1,
            "username": "testuser"
        }
    }

@app.post("/api/v1/auth/login")
async def login():
    return {
        "status": "success",
        "message": "登录成功",
        "data": {
            "access_token": "mock_token_12345",
            "token_type": "bearer",
            "user": {
                "id": 1,
                "username": "testuser"
            }
        }
    }

# 健康检查
@app.get("/")
async def root():
    return {"message": "小红书监控系统API正常运行", "status": "ok"}

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "xiaohongshu-monitor-api"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
