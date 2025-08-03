from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from api.database import get_db_session
from api.schemas import AccountCreate, AccountResponse, NoteResponse, StandardResponse
from api.models import Account, Note, MonitorTask, UsageQuota
from api.auth import get_current_active_user
from api.models import User
from api.dependencies import check_account_quota, extract_account_id_from_url, rate_limit
from api.tasks.account.tasks import crawl_account, delete_account as delete_account_task
from api.tasks.analytics.tasks import generate_account_report, compare_accounts
from api.cache import get_cache
from api.services.data_collector import DataCollector
from api.services.ai_analysis import AIAnalysisService

router = APIRouter(
    prefix="/accounts",
    tags=["accounts"],
    responses={401: {"description": "未授权"}}
)

@router.post("", response_model=StandardResponse)
async def add_account(
    request: Request,
    account_data: AccountCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session),
    quota: UsageQuota = Depends(check_account_quota)
):
    """
    添加监控账号
    """
    # 从URL提取账号ID
    account_id = extract_account_id_from_url(account_data.account_url)
    
    # 检查账号是否已存在
    existing_account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()
    
    if existing_account:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该账号已在监控列表中"
        )
    
    # 创建新账号
    new_account = Account(
        user_id=current_user.id,
        account_id=account_id,
        nickname=account_data.nickname or "未知",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        crawl_status="pending"
    )
    
    db.add(new_account)
    
    # 创建监控任务
    monitor_task = MonitorTask(
        user_id=current_user.id,
        task_type="account",
        target_id=account_id,
        frequency=24,  # 默认24小时更新一次
        status="active",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        next_run_at=datetime.utcnow()  # 立即运行第一次
    )
    
    db.add(monitor_task)
    
    # 更新用户配额
    quota.current_accounts += 1
    quota.updated_at = datetime.utcnow()
    
    # 提交所有变更
    db.commit()
    db.refresh(new_account)
    
    # 异步爬取账号数据
    task = crawl_account.delay(
        account_id=account_id,
        user_id=current_user.id,
        notes_limit=account_data.notes_limit
    )
    
    return {
        "status": "success",
        "message": "账号添加成功，正在爬取数据",
        "data": {
            "account_id": account_id,
            "task_id": task.id
        }
    }

@router.get("", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_accounts(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db_session)
):
    """
    获取所有监控账号
    """
    # 返回模拟账号数据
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
                "status": "active"
            },
            {
                "account_id": "acc_002",
                "nickname": "时尚博主Lisa",
                "follower_count": 72000,
                "engagement_rate": 7.2,
                "last_crawl_at": "2024-01-15T09:15:00Z",
                "status": "active"
            },
            {
                "account_id": "acc_003",
                "nickname": "生活记录者",
                "follower_count": 45000,
                "engagement_rate": 6.8,
                "last_crawl_at": "2024-01-15T08:45:00Z",
                "status": "active"
            }
        ]
    }


@router.get("/{account_id}", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_account(
    request: Request,
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取指定账号详情
    """
    # 获取指定账号
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )
    
    # 获取监控任务信息
    task = db.query(MonitorTask).filter(
        MonitorTask.target_id == account_id,
        MonitorTask.task_type == "account",
        MonitorTask.user_id == current_user.id
    ).first()
    
    # 构建响应数据
    account_data = {
        "id": account.id,
        "account_id": account.account_id,
        "nickname": account.nickname,
        "avatar_url": account.avatar_url,
        "follower_count": account.follower_count,
        "following_count": account.following_count,
        "notes_count": account.notes_count,
        "total_likes": account.total_likes,
        "created_at": account.created_at,
        "updated_at": account.updated_at,
        "last_crawl_at": account.last_crawl_at,
        "crawl_status": account.crawl_status,
        "monitoring": {
            "status": task.status if task else "inactive",
            "frequency": task.frequency if task else 0,
            "last_run_at": task.last_run_at if task else None,
            "next_run_at": task.next_run_at if task else None
        }
    }
    
    return {
        "status": "success",
        "data": account_data
    }

@router.get("/{account_id}/notes", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_account_notes(
    request: Request,
    account_id: str,
    skip: int = 0,
    limit: int = 20,
    sort_by: str = "publish_time",
    sort_order: str = "desc",
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取指定账号的笔记列表
    """
    # 检查账号是否属于当前用户
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )
    
    # 构建排序条件
    if sort_by not in ["publish_time", "like_count", "comment_count", "view_count", "engagement_rate"]:
        sort_by = "publish_time"
    
    if sort_order.lower() == "asc":
        order_by = getattr(Note, sort_by).asc()
    else:
        order_by = getattr(Note, sort_by).desc()
    
    # 获取笔记列表
    notes = db.query(Note).filter(
        Note.account_id == account_id
    ).order_by(order_by).offset(skip).limit(limit).all()
    
    # 构建响应数据
    notes_data = []
    for note in notes:
        notes_data.append({
            "id": note.id,
            "note_id": note.note_id,
            "title": note.title,
            "content_type": note.content_type,
            "publish_time": note.publish_time,
            "view_count": note.view_count,
            "like_count": note.like_count,
            "comment_count": note.comment_count,
            "share_count": note.share_count,
            "collect_count": note.collect_count,
            "engagement_rate": float(note.engagement_rate) if note.engagement_rate else 0
        })
    
    return {
        "status": "success",
        "data": notes_data
    }

@router.delete("/{account_id}", response_model=StandardResponse)
async def delete_account_route(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    删除监控账号
    """
    # 检查账号是否属于当前用户
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )
    
    # 更新用户配额
    quota = db.query(UsageQuota).filter(
        UsageQuota.user_id == current_user.id
    ).first()
    
    if quota and quota.current_accounts > 0:
        quota.current_accounts -= 1
        quota.updated_at = datetime.utcnow()
        db.commit()
    
    # 异步删除账号及相关数据
    task = delete_account_task.delay(
        account_id=account_id,
        user_id=current_user.id
    )
    
    return {
        "status": "success",
        "message": "账号删除任务已提交",
        "data": {"task_id": task.id}
    }

@router.get("/{account_id}/analytics", response_model=StandardResponse)
@rate_limit(times=30, seconds=60)
async def get_account_analytics(
    request: Request,
    account_id: str,
    refresh: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取账号分析报告
    """
    # 检查账号是否属于当前用户
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()
    
    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )
    
    # 尝试从缓存获取报告
    cache_key = f"account_report:{current_user.id}:{account_id}"
    report_data = None if refresh else get_cache(cache_key)
    
    if not report_data:
        # 异步生成新报告
        task = generate_account_report.delay(
            account_id=account_id,
            user_id=current_user.id
        )
        
        # 返回临时响应
        return {
            "status": "pending",
            "message": "正在生成报告，请稍后再试",
            "data": {"task_id": task.id}
        }
    
    return {
        "status": "success",
        "data": report_data
    }

@router.post("/compare", response_model=StandardResponse)
@rate_limit(times=20, seconds=60)
async def compare_accounts_route(
    request: Request,
    account_ids: List[str],
    refresh: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    比较多个账号数据
    """
    # 检查账号数量
    if len(account_ids) < 2 or len(account_ids) > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="比较账号数量应在2-5个之间"
        )
    
    # 检查所有账号是否属于当前用户
    accounts_count = db.query(func.count(Account.id)).filter(
        Account.account_id.in_(account_ids),
        Account.user_id == current_user.id
    ).scalar()
    
    if accounts_count != len(account_ids):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="部分账号不存在或不属于当前用户"
        )
    
    # 尝试从缓存获取报告
    cache_key = f"accounts_comparison:{current_user.id}:{'-'.join(account_ids)}"
    comparison_data = None if refresh else get_cache(cache_key)
    
    if not comparison_data:
        # 异步生成新比较
        task = compare_accounts.delay(
            account_ids=account_ids,
            user_id=current_user.id
        )
        
        # 返回临时响应
        return {
            "status": "pending",
            "message": "正在生成比较报告，请稍后再试",
            "data": {"task_id": task.id}
        }
    
    return {
        "status": "success",
        "data": comparison_data
    }

@router.post("/{account_id}/refresh", response_model=StandardResponse)
@rate_limit(times=10, seconds=60)
async def refresh_account_data(
    request: Request,
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    手动刷新账号数据
    """
    # 检查账号是否属于当前用户
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )

    try:
        # 使用数据采集服务
        async with DataCollector() as collector:
            account_data = await collector.collect_account_data(account_id, db)

            if "error" in account_data:
                return {
                    "status": "error",
                    "message": account_data["error"]
                }

            return {
                "status": "success",
                "message": "账号数据刷新成功",
                "data": account_data
            }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"刷新数据失败: {str(e)}"
        )

@router.get("/{account_id}/notes/{note_id}/analyze", response_model=StandardResponse)
@rate_limit(times=20, seconds=60)
async def analyze_note(
    request: Request,
    account_id: str,
    note_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    AI分析指定笔记
    """
    # 检查账号是否属于当前用户
    account = db.query(Account).filter(
        Account.account_id == account_id,
        Account.user_id == current_user.id
    ).first()

    if not account:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="账号不存在"
        )

    # 获取笔记数据
    note = db.query(Note).filter(
        Note.note_id == note_id,
        Note.account_id == account_id
    ).first()

    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="笔记不存在"
        )

    try:
        # 使用AI分析服务
        ai_service = AIAnalysisService()
        note_data = {
            "note_id": note.note_id,
            "title": note.title,
            "content_text": note.content_text,
            "like_count": note.like_count,
            "comment_count": note.comment_count,
            "collect_count": note.collect_count,
            "engagement_rate": float(note.engagement_rate) if note.engagement_rate else 0.0
        }

        analysis_result = await ai_service.analyze_viral_content(note_data, current_user.id, db)

        if "error" in analysis_result:
            return {
                "status": "error",
                "message": analysis_result["error"]
            }

        return {
            "status": "success",
            "data": analysis_result
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分析失败: {str(e)}"
        )