from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, text

from api.worker import celery_app
from api.database import SessionLocal
from api.models import Account, Note, Keyword, KeywordNote, MetricHistory, User
from api.config import settings
from api.cache import set_cache

@celery_app.task(name="api.tasks.analytics.generate_account_report")
def generate_account_report(account_id: str, user_id: int) -> Dict[str, Any]:
    """
    为指定账号生成分析报告
    
    参数:
        account_id: 账号ID
        user_id: 用户ID
    """
    db = SessionLocal()
    try:
        # 获取账号信息
        account = db.query(Account).filter(
            Account.account_id == account_id,
            Account.user_id == user_id
        ).first()
        
        if not account:
            return {"status": "error", "message": "账号不存在"}
        
        # 获取账号笔记数据
        notes = db.query(Note).filter(
            Note.account_id == account_id
        ).order_by(Note.publish_time.desc()).all()
        
        # 获取账号历史数据
        follower_history = db.query(MetricHistory).filter(
            MetricHistory.entity_type == "account",
            MetricHistory.entity_id == account_id,
            MetricHistory.metric_name == "follower_count"
        ).order_by(MetricHistory.recorded_at).all()
        
        # 计算基本统计数据
        total_notes = len(notes)
        if total_notes == 0:
            return {"status": "error", "message": "账号没有笔记数据"}
        
        total_likes = sum(note.like_count for note in notes)
        total_comments = sum(note.comment_count for note in notes)
        total_collects = sum(note.collect_count for note in notes)
        total_shares = sum(note.share_count for note in notes)
        total_views = sum(note.view_count for note in notes)
        
        avg_likes = total_likes / total_notes
        avg_comments = total_comments / total_notes
        avg_collects = total_collects / total_notes
        avg_shares = total_shares / total_notes
        avg_views = total_views / total_notes
        
        # 计算互动率
        if total_views > 0:
            engagement_rate = (total_likes + total_comments + total_shares + total_collects) / total_views
        else:
            engagement_rate = 0
        
        # 计算爆文比例 (互动率>5%的笔记)
        viral_notes = [note for note in notes if note.engagement_rate > 0.05]
        viral_rate = len(viral_notes) / total_notes if total_notes > 0 else 0
        
        # 计算发文频率
        if len(notes) >= 2:
            # 计算平均发文间隔
            publish_dates = sorted([note.publish_time for note in notes if note.publish_time])
            if len(publish_dates) >= 2:
                date_diffs = [(publish_dates[i] - publish_dates[i+1]).total_seconds() / 86400 
                            for i in range(len(publish_dates)-1)]
                avg_interval = sum(date_diffs) / len(date_diffs)
                posts_per_week = 7 / avg_interval if avg_interval > 0 else 0
            else:
                posts_per_week = 0
        else:
            posts_per_week = 0
        
        # 粉丝增长率
        follower_growth_rate = 0
        if len(follower_history) >= 2:
            oldest = follower_history[0].metric_value
            newest = follower_history[-1].metric_value
            days = (follower_history[-1].recorded_at - follower_history[0].recorded_at).days
            if days > 0 and oldest > 0:
                follower_growth_rate = (newest - oldest) / oldest / days * 30  # 月增长率
        
        # 构建趋势数据
        trends_data = []
        for history in follower_history:
            trends_data.append({
                "date": history.recorded_at.strftime("%Y-%m-%d"),
                "follower_count": history.metric_value
            })
        
        # 获取互动率最高的笔记（即爆文）
        top_notes_data = []
        for note in sorted(notes, key=lambda x: x.engagement_rate, reverse=True)[:5]:
            top_notes_data.append({
                "note_id": note.note_id,
                "title": note.title or "无标题",
                "publish_time": note.publish_time.strftime("%Y-%m-%d") if note.publish_time else None,
                "engagement_rate": float(note.engagement_rate) if note.engagement_rate else 0,
                "like_count": note.like_count,
                "comment_count": note.comment_count,
                "view_count": note.view_count
            })
        
        # 构建报告数据
        report_data = {
            "account_id": account_id,
            "nickname": account.nickname,
            "stats": {
                "follower_count": account.follower_count,
                "following_count": account.following_count,
                "notes_count": account.notes_count,
                "total_likes": account.total_likes,
                "avg_engagement_rate": float(engagement_rate),
                "viral_notes_rate": float(viral_rate),
                "posts_per_week": float(posts_per_week),
                "follower_growth_rate": float(follower_growth_rate)
            },
            "trends": trends_data,
            "top_notes": top_notes_data
        }
        
        # 缓存报告数据
        cache_key = f"account_report:{user_id}:{account_id}"
        set_cache(cache_key, report_data, ttl=86400)  # 缓存24小时
        
        return {
            "status": "success",
            "account_id": account_id,
            "message": "账号报告生成成功",
            "data": report_data
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.analytics.generate_keyword_report")
def generate_keyword_report(keyword_text: str, user_id: int) -> Dict[str, Any]:
    """
    为指定关键词生成分析报告
    
    参数:
        keyword_text: 关键词文本
        user_id: 用户ID
    """
    db = SessionLocal()
    try:
        # 获取关键词信息
        keyword = db.query(Keyword).filter(
            Keyword.keyword == keyword_text,
            Keyword.user_id == user_id
        ).first()
        
        if not keyword:
            return {"status": "error", "message": "关键词不存在"}
        
        # 获取关键词笔记数据
        keyword_notes = db.query(KeywordNote).filter(
            KeywordNote.keyword_id == keyword.id
        ).order_by(KeywordNote.engagement_score.desc()).all()
        
        # 获取关键词历史数据
        heat_history = db.query(MetricHistory).filter(
            MetricHistory.entity_type == "keyword",
            MetricHistory.entity_id == keyword_text,
            MetricHistory.metric_name == "heat_score"
        ).order_by(MetricHistory.recorded_at).all()
        
        # 构建趋势数据
        trends_data = []
        for history in heat_history:
            trends_data.append({
                "date": history.recorded_at.strftime("%Y-%m-%d"),
                "heat_score": history.metric_value
            })
        
        # 计算热度变化趋势
        heat_trend = 0
        if len(heat_history) >= 2:
            oldest = heat_history[0].metric_value
            newest = heat_history[-1].metric_value
            days = (heat_history[-1].recorded_at - heat_history[0].recorded_at).days
            if days > 0 and oldest > 0:
                heat_trend = (newest - oldest) / oldest / days * 7  # 周变化率
        
        # 获取热门笔记数据
        hot_notes_data = []
        for kn in keyword_notes[:10]:  # 只取前10条
            hot_notes_data.append({
                "note_id": kn.note_id,
                "title": kn.title or "无标题",
                "author": kn.author_nickname,
                "publish_time": kn.publish_time.strftime("%Y-%m-%d") if kn.publish_time else None,
                "engagement_score": kn.engagement_score,
                "content_summary": kn.content_summary or ""
            })
        
        # 构建报告数据
        report_data = {
            "keyword": keyword_text,
            "heat_score": keyword.heat_score,
            "trend_direction": keyword.trend_direction or "stable",
            "stats": {
                "related_notes_count": keyword.related_notes_count,
                "avg_engagement": float(keyword.avg_engagement) if keyword.avg_engagement else 0,
                "heat_trend": float(heat_trend)
            },
            "trends": trends_data,
            "hot_notes": hot_notes_data
        }
        
        # 缓存报告数据
        cache_key = f"keyword_report:{user_id}:{keyword_text}"
        set_cache(cache_key, report_data, ttl=86400)  # 缓存24小时
        
        return {
            "status": "success",
            "keyword": keyword_text,
            "message": "关键词报告生成成功",
            "data": report_data
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.analytics.generate_daily_reports")
def generate_daily_reports():
    """生成所有用户的每日报告"""
    db = SessionLocal()
    try:
        # 获取所有用户
        users = db.query(User).all()
        
        total_reports = 0
        
        for user in users:
            # 获取用户的所有账号
            accounts = db.query(Account).filter(Account.user_id == user.id).all()
            
            for account in accounts:
                # 异步生成账号报告
                generate_account_report.delay(
                    account_id=account.account_id,
                    user_id=user.id
                )
                total_reports += 1
            
            # 获取用户的所有关键词
            keywords = db.query(Keyword).filter(Keyword.user_id == user.id).all()
            
            for keyword in keywords:
                # 异步生成关键词报告
                generate_keyword_report.delay(
                    keyword_text=keyword.keyword,
                    user_id=user.id
                )
                total_reports += 1
        
        return {
            "status": "success",
            "message": f"已安排{total_reports}个报告生成任务"
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.analytics.clean_expired_data")
def clean_expired_data():
    """清理过期数据"""
    db = SessionLocal()
    try:
        # 获取所有用户
        users = db.query(User).all()
        
        for user in users:
            # 获取用户计划对应的数据保留天数
            if user.plan_type == "free":
                retention_days = 30
            elif user.plan_type == "basic":
                retention_days = 90
            elif user.plan_type == "pro":
                retention_days = 365
            else:  # admin或未知类型
                retention_days = 9999
            
            # 计算过期日期
            expire_date = datetime.utcnow() - timedelta(days=retention_days)
            
            # 删除过期的历史指标数据
            db.query(MetricHistory).filter(
                MetricHistory.recorded_at < expire_date
            ).delete(synchronize_session=False)
        
        # 提交变更
        db.commit()
        
        return {
            "status": "success",
            "message": "过期数据清理完成"
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.analytics.compare_accounts")
def compare_accounts(account_ids: List[str], user_id: int) -> Dict[str, Any]:
    """
    比较多个账号的数据
    
    参数:
        account_ids: 账号ID列表
        user_id: 用户ID
    """
    db = SessionLocal()
    try:
        # 限制比较的账号数量
        if len(account_ids) < 2 or len(account_ids) > 5:
            return {
                "status": "error", 
                "message": "比较账号数量应在2-5个之间"
            }
        
        # 获取账号信息
        accounts = db.query(Account).filter(
            Account.account_id.in_(account_ids),
            Account.user_id == user_id
        ).all()
        
        # 检查是否所有请求的账号都存在
        if len(accounts) != len(account_ids):
            return {
                "status": "error", 
                "message": "部分账号不存在或不属于当前用户"
            }
        
        # 构建比较数据
        comparison_data = []
        
        for account in accounts:
            # 获取账号的笔记
            notes = db.query(Note).filter(
                Note.account_id == account.account_id
            ).all()
            
            # 计算互动率
            total_views = sum(note.view_count for note in notes) or 1
            total_interactions = sum(note.like_count + note.comment_count + note.share_count + note.collect_count 
                                  for note in notes)
            engagement_rate = total_interactions / total_views
            
            # 计算爆文比例
            viral_notes = [note for note in notes if note.engagement_rate > 0.05]
            viral_rate = len(viral_notes) / len(notes) if len(notes) > 0 else 0
            
            # 获取内容类型分布
            content_types = {}
            for note in notes:
                content_type = note.content_type or "unknown"
                content_types[content_type] = content_types.get(content_type, 0) + 1
            
            # 获取发文时间分布
            time_distribution = {}
            for note in notes:
                if note.publish_time:
                    hour = note.publish_time.hour
                    time_bucket = f"{hour}-{(hour+1)%24}"
                    time_distribution[time_bucket] = time_distribution.get(time_bucket, 0) + 1
            
            # 构建账号比较数据
            account_data = {
                "account_id": account.account_id,
                "nickname": account.nickname,
                "follower_count": account.follower_count,
                "notes_count": account.notes_count,
                "engagement_rate": float(engagement_rate),
                "viral_rate": float(viral_rate),
                "content_types": content_types,
                "time_distribution": time_distribution
            }
            
            comparison_data.append(account_data)
        
        # 缓存比较数据
        cache_key = f"accounts_comparison:{user_id}:{'-'.join(account_ids)}"
        set_cache(cache_key, comparison_data, ttl=3600)  # 缓存1小时
        
        return {
            "status": "success",
            "message": "账号比较分析完成",
            "data": comparison_data
        }
    
    finally:
        db.close() 