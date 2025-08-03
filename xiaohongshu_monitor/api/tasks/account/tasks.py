from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from api.worker import celery_app
from api.database import SessionLocal
from api.models import Account, Note, MonitorTask, MetricHistory
from api.config import settings
from scrapers.account_scraper import AccountScraper

@celery_app.task(name="api.tasks.account.crawl_account")
def crawl_account(account_id: str, user_id: int, notes_limit: int = 30) -> Dict[str, Any]:
    """
    爬取小红书账号信息
    
    参数:
        account_id: 小红书账号ID
        user_id: 用户ID
        notes_limit: 笔记限制数量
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
        
        # 更新账号状态为爬取中
        account.crawl_status = "crawling"
        db.commit()
        
        # 创建爬虫实例
        scraper = AccountScraper(
            use_proxy=settings.USE_PROXY,
            proxy_url=settings.PROXY_POOL_URL
        )
        
        try:
            # 爬取账号基本信息
            account_data = scraper.get_account_info(account_id)
            
            # 更新账号信息
            account.nickname = account_data.get("nickname")
            account.avatar_url = account_data.get("avatar_url")
            account.follower_count = account_data.get("follower_count", 0)
            account.following_count = account_data.get("following_count", 0)
            account.notes_count = account_data.get("notes_count", 0)
            account.total_likes = account_data.get("total_likes", 0)
            account.last_crawl_at = datetime.utcnow()
            account.crawl_status = "success"
            
            # 记录历史数据
            metrics = ["follower_count", "notes_count", "total_likes"]
            for metric in metrics:
                history = MetricHistory(
                    entity_type="account",
                    entity_id=account_id,
                    metric_name=metric,
                    metric_value=getattr(account, metric, 0)
                )
                db.add(history)
            
            # 爬取笔记列表
            notes_data = scraper.get_notes(account_id, limit=notes_limit)
            
            # 处理笔记数据
            for note_data in notes_data:
                note_id = note_data.get("note_id")
                
                # 检查笔记是否存在
                note = db.query(Note).filter(Note.note_id == note_id).first()
                
                if note:
                    # 更新现有笔记
                    note.title = note_data.get("title", note.title)
                    note.content_text = note_data.get("content_text", note.content_text)
                    note.content_type = note_data.get("content_type", note.content_type)
                    note.publish_time = note_data.get("publish_time", note.publish_time)
                    note.view_count = note_data.get("view_count", note.view_count)
                    note.like_count = note_data.get("like_count", note.like_count)
                    note.comment_count = note_data.get("comment_count", note.comment_count)
                    note.share_count = note_data.get("share_count", note.share_count)
                    note.collect_count = note_data.get("collect_count", note.collect_count)
                    
                    # 计算互动率
                    if note.view_count > 0:
                        engagement = (note.like_count + note.comment_count + 
                                    note.share_count + note.collect_count) / note.view_count
                        note.engagement_rate = min(engagement, 1.0)  # 最大值为1.0
                    
                    note.updated_at = datetime.utcnow()
                else:
                    # 创建新笔记
                    view_count = note_data.get("view_count", 0)
                    like_count = note_data.get("like_count", 0)
                    comment_count = note_data.get("comment_count", 0)
                    share_count = note_data.get("share_count", 0)
                    collect_count = note_data.get("collect_count", 0)
                    
                    # 计算互动率
                    engagement_rate = 0
                    if view_count > 0:
                        engagement = (like_count + comment_count + 
                                    share_count + collect_count) / view_count
                        engagement_rate = min(engagement, 1.0)  # 最大值为1.0
                    
                    note = Note(
                        note_id=note_id,
                        account_id=account_id,
                        title=note_data.get("title"),
                        content_text=note_data.get("content_text"),
                        content_type=note_data.get("content_type"),
                        publish_time=note_data.get("publish_time"),
                        view_count=view_count,
                        like_count=like_count,
                        comment_count=comment_count,
                        share_count=share_count,
                        collect_count=collect_count,
                        engagement_rate=engagement_rate
                    )
                    db.add(note)
                
                # 记录笔记指标历史
                metrics = ["view_count", "like_count", "comment_count"]
                for metric in metrics:
                    history = MetricHistory(
                        entity_type="note",
                        entity_id=note_id,
                        metric_name=metric,
                        metric_value=getattr(note, metric, 0)
                    )
                    db.add(history)
            
            # 提交所有变更
            db.commit()
            
            # 更新监控任务状态
            task = db.query(MonitorTask).filter(
                MonitorTask.user_id == user_id,
                MonitorTask.task_type == "account",
                MonitorTask.target_id == account_id
            ).first()
            
            if task:
                task.last_run_at = datetime.utcnow()
                task.next_run_at = datetime.utcnow() + timedelta(hours=task.frequency)
                task.status = "active"
                db.commit()
            
            return {
                "status": "success",
                "account_id": account_id,
                "notes_count": len(notes_data),
                "message": "账号数据爬取成功"
            }
        
        except Exception as e:
            # 爬取失败
            account.crawl_status = "failed"
            db.commit()
            return {"status": "error", "message": f"爬取失败: {str(e)}"}
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.account.update_all_accounts_base_info")
def update_all_accounts_base_info():
    """更新所有账号的基本信息"""
    db = SessionLocal()
    try:
        # 获取所有活跃的账号监控任务
        tasks = db.query(MonitorTask).filter(
            MonitorTask.task_type == "account",
            MonitorTask.status == "active",
            MonitorTask.next_run_at <= datetime.utcnow()
        ).all()
        
        for task in tasks:
            # 对每个任务异步执行爬取
            crawl_account.delay(
                account_id=task.target_id,
                user_id=task.user_id
            )
        
        return {
            "status": "success",
            "message": f"已安排{len(tasks)}个账号更新任务"
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.account.update_all_notes_data")
def update_all_notes_data():
    """更新所有笔记数据"""
    db = SessionLocal()
    try:
        # 获取所有账号
        accounts = db.query(Account).all()
        
        for account in accounts:
            # 获取该账号的最新30条笔记
            notes = db.query(Note).filter(
                Note.account_id == account.account_id
            ).order_by(
                Note.publish_time.desc()
            ).limit(30).all()
            
            # 创建爬虫实例
            scraper = AccountScraper(
                use_proxy=settings.USE_PROXY,
                proxy_url=settings.PROXY_POOL_URL
            )
            
            for note in notes:
                try:
                    # 爬取笔记详细信息
                    note_data = scraper.get_note_detail(note.note_id)
                    
                    # 更新笔记信息
                    note.view_count = note_data.get("view_count", note.view_count)
                    note.like_count = note_data.get("like_count", note.like_count)
                    note.comment_count = note_data.get("comment_count", note.comment_count)
                    note.share_count = note_data.get("share_count", note.share_count)
                    note.collect_count = note_data.get("collect_count", note.collect_count)
                    
                    # 计算互动率
                    if note.view_count > 0:
                        engagement = (note.like_count + note.comment_count + 
                                    note.share_count + note.collect_count) / note.view_count
                        note.engagement_rate = min(engagement, 1.0)  # 最大值为1.0
                    
                    note.updated_at = datetime.utcnow()
                    
                    # 记录笔记指标历史
                    metrics = ["view_count", "like_count", "comment_count"]
                    for metric in metrics:
                        history = MetricHistory(
                            entity_type="note",
                            entity_id=note.note_id,
                            metric_name=metric,
                            metric_value=getattr(note, metric, 0)
                        )
                        db.add(history)
                
                except Exception as e:
                    # 忽略单个笔记的错误，继续处理其他笔记
                    print(f"更新笔记失败: {note.note_id}, 错误: {str(e)}")
                    continue
        
        # 提交所有变更
        db.commit()
        
        return {
            "status": "success",
            "message": f"已更新{len(accounts)}个账号的笔记数据"
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.account.delete_account")
def delete_account(account_id: str, user_id: int):
    """删除账号和相关数据"""
    db = SessionLocal()
    try:
        # 删除账号
        account = db.query(Account).filter(
            Account.account_id == account_id,
            Account.user_id == user_id
        ).first()
        
        if not account:
            return {"status": "error", "message": "账号不存在"}
        
        # 删除相关的笔记
        db.query(Note).filter(Note.account_id == account_id).delete()
        
        # 删除相关的监控任务
        db.query(MonitorTask).filter(
            MonitorTask.target_id == account_id,
            MonitorTask.task_type == "account",
            MonitorTask.user_id == user_id
        ).delete()
        
        # 删除相关的指标历史
        db.query(MetricHistory).filter(
            MetricHistory.entity_type == "account",
            MetricHistory.entity_id == account_id
        ).delete()
        
        # 删除账号
        db.delete(account)
        
        # 提交所有变更
        db.commit()
        
        return {
            "status": "success",
            "message": "账号及相关数据已删除"
        }
    
    finally:
        db.close() 