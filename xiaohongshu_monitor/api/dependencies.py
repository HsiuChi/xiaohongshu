import time
from fastapi import Request, Depends, HTTPException, status
from sqlalchemy.orm import Session
from redis.client import Redis

from .database import get_db_session
from .cache import get_redis_client
from .models import User, UsageQuota
from .auth import get_current_active_user

def get_redis():
    """获取Redis客户端"""
    return get_redis_client()

def log_request(request: Request, db: Session = Depends(get_db_session), current_user: User = Depends(get_current_active_user)):
    """记录API请求日志"""
    # 获取请求开始时间
    start_time = time.time()
    
    # 在请求上下文中保存数据，供中间件使用
    request.state.start_time = start_time
    request.state.user_id = current_user.id
    
    # 返回数据库会话和当前用户
    return {"db": db, "user": current_user}

def check_account_quota(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db_session)):
    """检查用户账号监控配额"""
    # 获取用户配额信息
    quota = db.query(UsageQuota).filter(UsageQuota.user_id == current_user.id).first()
    
    # 如果不存在配额记录，则创建一个
    if not quota:
        quota = UsageQuota(user_id=current_user.id)
        db.add(quota)
        db.commit()
        db.refresh(quota)
    
    # 检查是否超过配额
    if quota.current_accounts >= quota.max_accounts:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"已达到最大账号监控数量限制 ({quota.max_accounts})"
        )
    
    return quota

def check_keyword_quota(current_user: User = Depends(get_current_active_user), db: Session = Depends(get_db_session)):
    """检查用户关键词监控配额"""
    # 获取用户配额信息
    quota = db.query(UsageQuota).filter(UsageQuota.user_id == current_user.id).first()
    
    # 如果不存在配额记录，则创建一个
    if not quota:
        quota = UsageQuota(user_id=current_user.id)
        db.add(quota)
        db.commit()
        db.refresh(quota)
    
    # 检查是否超过配额
    if quota.current_keywords >= quota.max_keywords:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"已达到最大关键词监控数量限制 ({quota.max_keywords})"
        )
    
    return quota

def get_user_plan_limits(current_user: User = Depends(get_current_active_user)):
    """获取用户计划限制"""
    # 根据用户计划类型返回相应的限制配置
    plan_limits = {
        "free": {
            "max_accounts": 2,
            "max_keywords": 1,
            "data_retention_days": 30,
            "api_rate_limit": 60  # 每分钟请求数
        },
        "basic": {
            "max_accounts": 5,
            "max_keywords": 3,
            "data_retention_days": 90,
            "api_rate_limit": 120  # 每分钟请求数
        },
        "pro": {
            "max_accounts": 20,
            "max_keywords": 10,
            "data_retention_days": 365,
            "api_rate_limit": 300  # 每分钟请求数
        },
        "admin": {
            "max_accounts": 999,
            "max_keywords": 999,
            "data_retention_days": 9999,
            "api_rate_limit": 9999  # 每分钟请求数
        }
    }
    
    return plan_limits.get(current_user.plan_type, plan_limits["free"])

def rate_limit(times: int = 60, seconds: int = 60):
    """
    限制API请求频率的装饰器
    
    参数:
        times: 在时间段内允许的最大请求次数
        seconds: 时间段长度（秒）
    """
    def decorator(func):
        async def wrapper(request: Request, current_user: User = Depends(get_current_active_user), *args, **kwargs):
            # 获取用户计划对应的限制
            plan_limits = get_user_plan_limits(current_user)
            actual_limit = plan_limits["api_rate_limit"]
            
            # 构建Redis键
            key = f"rate_limit:{current_user.id}:{request.url.path}"
            
            # 获取当前计数
            current = redis_client.get(key)
            ttl = redis_client.ttl(key)
            
            if current and int(current) >= actual_limit:
                # 如果已经达到限制，则返回错误
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"请求频率超出限制，请在{ttl}秒后重试"
                )
            
            # 增加计数
            pipe = redis_client.pipeline()
            if not current:
                pipe.set(key, 1, ex=seconds)
            else:
                pipe.incr(key)
                if ttl == -1:  # 如果没有设置过期时间
                    pipe.expire(key, seconds)
            pipe.execute()
            
            # 调用原始函数
            return await func(request=request, current_user=current_user, *args, **kwargs)
        
        return wrapper
    
    return decorator

def extract_account_id_from_url(url: str) -> str:
    """从小红书URL中提取账号ID"""
    import re
    
    # 处理格式：https://www.xiaohongshu.com/user/profile/5e5f5e5f5e5f5e5f5e5f5e5f
    profile_pattern = r'xiaohongshu\.com/user/profile/([a-zA-Z0-9]+)'
    
    # 匹配URL中的账号ID
    profile_match = re.search(profile_pattern, url)
    
    if profile_match:
        return profile_match.group(1)
    
    # 如果URL中不包含账号ID，则尝试直接使用URL作为ID
    return url.strip() 