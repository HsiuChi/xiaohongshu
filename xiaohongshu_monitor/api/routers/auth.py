from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Dict, Any

from api.database import get_db_session
from api.schemas import UserCreate, UserResponse, Token, UserLogin, StandardResponse
from api.models import User, UsageQuota
from api.auth import authenticate_user, create_access_token, get_password_hash, get_current_active_user
from api.dependencies import get_user_plan_limits
from api.config import settings

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    responses={401: {"description": "未授权"}}
)

# 测试路由
@router.get("/test")
async def test_route():
    return {"message": "Auth router is working!"}

# 移除OPTIONS处理器，让CORS中间件处理
# @router.options("/register")
# async def register_options():
#     return {"message": "OK"}

# @router.options("/login")
# async def login_options():
#     return {"message": "OK"}

@router.post("/register", response_model=StandardResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db_session)
):
    """
    注册新用户
    """
    import logging
    print(f"=== 注册请求开始 ===")
    print(f"username={user_data.username}, email={user_data.email}")
    logging.info(f"注册请求: username={user_data.username}, email={user_data.email}")

    # 检查用户名是否已存在
    print("正在检查用户名是否存在...")
    db_user = db.query(User).filter(User.username == user_data.username).first()
    print(f"用户名检查结果: {db_user}")

    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在（如果提供了邮箱）
    if user_data.email:
        db_email = db.query(User).filter(User.email == user_data.email).first()
        if db_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在"
            )
    
    # 创建新用户
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        plan_type="free",  # 默认为免费计划
        created_at=datetime.utcnow()
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # 创建用户配额
    quota = UsageQuota(
        user_id=new_user.id,
        max_accounts=2,
        max_keywords=1,
        current_accounts=0,
        current_keywords=0
    )
    
    db.add(quota)
    db.commit()
    
    return {
        "status": "success",
        "message": "用户注册成功",
        "data": {
            "id": new_user.id,
            "username": new_user.username
        }
    }

@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db_session)
):
    """
    获取访问令牌
    """
    # 验证用户
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    # 更新用户最后登录时间
    user.last_login_at = datetime.utcnow()
    db.commit()
    
    return {
        "access_token": access_token, 
        "token_type": "bearer"
    }

@router.post("/login", response_model=StandardResponse)
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db_session)
):
    """
    用户登录
    """
    # 验证用户
    user = authenticate_user(db, login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username},
        expires_delta=access_token_expires
    )
    
    # 更新用户最后登录时间
    user.last_login_at = datetime.utcnow()
    db.commit()
    
    return {
        "status": "success",
        "message": "登录成功",
        "data": {
            "id": user.id,
            "username": user.username,
            "plan_type": user.plan_type,
            "access_token": access_token,
            "token_type": "bearer"
        }
    }

@router.get("/me", response_model=UserResponse)
async def read_users_me(
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户信息
    """
    return current_user

@router.get("/usage", response_model=StandardResponse)
async def get_user_usage(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取当前用户的使用配额
    """
    # 获取用户配额
    quota = db.query(UsageQuota).filter(UsageQuota.user_id == current_user.id).first()
    
    if not quota:
        # 创建默认配额
        plan_limits = get_user_plan_limits(current_user)
        quota = UsageQuota(
            user_id=current_user.id,
            max_accounts=plan_limits["max_accounts"],
            max_keywords=plan_limits["max_keywords"],
            current_accounts=0,
            current_keywords=0
        )
        db.add(quota)
        db.commit()
        db.refresh(quota)
    
    # 获取实际计划限制
    plan_limits = get_user_plan_limits(current_user)
    
    return {
        "status": "success",
        "data": {
            "usage": {
                "accounts": {
                    "used": quota.current_accounts,
                    "limit": quota.max_accounts
                },
                "keywords": {
                    "used": quota.current_keywords,
                    "limit": quota.max_keywords
                }
            },
            "plan": {
                "type": current_user.plan_type,
                "expires_at": current_user.plan_expires_at,
                "data_retention_days": plan_limits["data_retention_days"],
                "api_rate_limit": plan_limits["api_rate_limit"]
            }
        }
    } 