from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta

from api.database import get_db_session
from api.schemas import KeywordCreate, KeywordResponse, StandardResponse
from api.models import Keyword, KeywordNote, MonitorTask, UsageQuota
from api.auth import get_current_active_user
from api.models import User
from api.dependencies import check_keyword_quota, rate_limit
from api.tasks.keyword.tasks import crawl_keyword, delete_keyword as delete_keyword_task
from api.tasks.analytics.tasks import generate_keyword_report
from api.cache import get_cache

router = APIRouter(
    prefix="/keywords",
    tags=["keywords"],
    responses={401: {"description": "未授权"}}
)

@router.post("", response_model=StandardResponse)
async def add_keyword(
    keyword_data: KeywordCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session),
    quota: UsageQuota = Depends(check_keyword_quota)
):
    """
    添加监控关键词
    """
    keyword_text = keyword_data.keyword.strip()
    
    # 检查关键词是否已存在
    existing_keyword = db.query(Keyword).filter(
        Keyword.keyword == keyword_text,
        Keyword.user_id == current_user.id
    ).first()
    
    if existing_keyword:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该关键词已在监控列表中"
        )
    
    # 创建新关键词
    new_keyword = Keyword(
        user_id=current_user.id,
        keyword=keyword_text,
        heat_score=0,
        trend_direction="stable",
        related_notes_count=0,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    db.add(new_keyword)
    
    # 创建监控任务
    monitor_task = MonitorTask(
        user_id=current_user.id,
        task_type="keyword",
        target_id=keyword_text,
        frequency=6,  # 默认6小时更新一次
        status="active",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
        next_run_at=datetime.utcnow()  # 立即运行第一次
    )
    
    db.add(monitor_task)
    
    # 更新用户配额
    quota.current_keywords += 1
    quota.updated_at = datetime.utcnow()
    
    # 提交所有变更
    db.commit()
    db.refresh(new_keyword)
    
    # 异步爬取关键词数据
    task = crawl_keyword.delay(
        keyword_text=keyword_text,
        user_id=current_user.id
    )
    
    return {
        "status": "success",
        "message": "关键词添加成功，正在爬取数据",
        "data": {
            "keyword": keyword_text,
            "task_id": task.id
        }
    }

@router.get("", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_keywords(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取所有监控关键词
    """
    # 获取用户的所有关键词
    keywords = db.query(Keyword).filter(
        Keyword.user_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    # 将ORM对象转换为响应模型
    keywords_data = []
    for keyword in keywords:
        keywords_data.append({
            "id": keyword.id,
            "keyword": keyword.keyword,
            "heat_score": keyword.heat_score,
            "trend_direction": keyword.trend_direction,
            "related_notes_count": keyword.related_notes_count,
            "avg_engagement": float(keyword.avg_engagement) if keyword.avg_engagement else 0,
            "created_at": keyword.created_at,
            "updated_at": keyword.updated_at,
            "last_crawl_at": keyword.last_crawl_at
        })
    
    return {
        "status": "success",
        "data": keywords_data
    }

@router.get("/{keyword_id}", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_keyword(
    request: Request,
    keyword_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取指定关键词详情
    """
    # 获取指定关键词
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()
    
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关键词不存在"
        )
    
    # 获取监控任务信息
    task = db.query(MonitorTask).filter(
        MonitorTask.target_id == keyword.keyword,
        MonitorTask.task_type == "keyword",
        MonitorTask.user_id == current_user.id
    ).first()
    
    # 构建响应数据
    keyword_data = {
        "id": keyword.id,
        "keyword": keyword.keyword,
        "heat_score": keyword.heat_score,
        "trend_direction": keyword.trend_direction,
        "related_notes_count": keyword.related_notes_count,
        "avg_engagement": float(keyword.avg_engagement) if keyword.avg_engagement else 0,
        "created_at": keyword.created_at,
        "updated_at": keyword.updated_at,
        "last_crawl_at": keyword.last_crawl_at,
        "monitoring": {
            "status": task.status if task else "inactive",
            "frequency": task.frequency if task else 0,
            "last_run_at": task.last_run_at if task else None,
            "next_run_at": task.next_run_at if task else None
        }
    }
    
    return {
        "status": "success",
        "data": keyword_data
    }

@router.get("/{keyword_id}/notes", response_model=StandardResponse)
@rate_limit(times=60, seconds=60)
async def get_keyword_notes(
    request: Request,
    keyword_id: int,
    skip: int = 0,
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取指定关键词的热门笔记
    """
    # 检查关键词是否属于当前用户
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()
    
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关键词不存在"
        )
    
    # 获取关键词热门笔记
    keyword_notes = db.query(KeywordNote).filter(
        KeywordNote.keyword_id == keyword_id
    ).order_by(KeywordNote.engagement_score.desc()).offset(skip).limit(limit).all()
    
    # 构建响应数据
    notes_data = []
    for kn in keyword_notes:
        notes_data.append({
            "id": kn.id,
            "note_id": kn.note_id,
            "title": kn.title,
            "author_nickname": kn.author_nickname,
            "publish_time": kn.publish_time,
            "engagement_score": kn.engagement_score,
            "content_summary": kn.content_summary
        })
    
    return {
        "status": "success",
        "data": notes_data
    }

@router.delete("/{keyword_id}", response_model=StandardResponse)
async def delete_keyword_route(
    keyword_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    删除监控关键词
    """
    # 检查关键词是否属于当前用户
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()
    
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关键词不存在"
        )
    
    # 更新用户配额
    quota = db.query(UsageQuota).filter(
        UsageQuota.user_id == current_user.id
    ).first()
    
    if quota and quota.current_keywords > 0:
        quota.current_keywords -= 1
        quota.updated_at = datetime.utcnow()
        db.commit()
    
    # 异步删除关键词及相关数据
    task = delete_keyword_task.delay(
        keyword_text=keyword.keyword,
        user_id=current_user.id
    )
    
    return {
        "status": "success",
        "message": "关键词删除任务已提交",
        "data": {"task_id": task.id}
    }

@router.get("/{keyword_id}/analytics", response_model=StandardResponse)
@rate_limit(times=30, seconds=60)
async def get_keyword_analytics(
    request: Request,
    keyword_id: int,
    refresh: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取关键词分析报告
    """
    # 检查关键词是否属于当前用户
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()
    
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关键词不存在"
        )
    
    # 尝试从缓存获取报告
    cache_key = f"keyword_report:{current_user.id}:{keyword.keyword}"
    report_data = None if refresh else get_cache(cache_key)
    
    if not report_data:
        # 异步生成新报告
        task = generate_keyword_report.delay(
            keyword_text=keyword.keyword,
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

@router.post("/{keyword_id}/refresh", response_model=StandardResponse)
async def refresh_keyword(
    keyword_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    手动刷新关键词数据
    """
    # 检查关键词是否属于当前用户
    keyword = db.query(Keyword).filter(
        Keyword.id == keyword_id,
        Keyword.user_id == current_user.id
    ).first()
    
    if not keyword:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关键词不存在"
        )
    
    # 异步爬取关键词数据
    task = crawl_keyword.delay(
        keyword_text=keyword.keyword,
        user_id=current_user.id
    )
    
    return {
        "status": "success",
        "message": "关键词数据刷新任务已提交",
        "data": {"task_id": task.id}
    } 