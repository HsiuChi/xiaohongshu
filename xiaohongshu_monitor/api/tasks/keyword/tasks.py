from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func

from api.worker import celery_app
from api.database import SessionLocal
from api.models import Keyword, KeywordNote, Note, MonitorTask, MetricHistory
from api.config import settings
from scrapers.keyword_scraper import KeywordScraper

@celery_app.task(name="api.tasks.keyword.crawl_keyword")
def crawl_keyword(keyword_text: str, user_id: int) -> Dict[str, Any]:
    """
    爬取关键词相关数据
    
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
        
        # 创建爬虫实例
        scraper = KeywordScraper(
            use_proxy=settings.USE_PROXY,
            proxy_url=settings.PROXY_POOL_URL
        )
        
        try:
            # 爬取关键词搜索结果
            search_data = scraper.search_keyword(keyword_text)
            
            # 计算热度值
            notes_count = len(search_data.get("notes", []))
            avg_likes = search_data.get("avg_likes", 0)
            avg_comments = search_data.get("avg_comments", 0)
            trend_factor = search_data.get("trend_factor", 1.0)
            
            # 热度计算公式: 40%笔记数 + 35%平均互动率 + 25%增长趋势
            heat_score = int(
                (notes_count * 0.4) + 
                ((avg_likes + avg_comments) * 0.35) + 
                (trend_factor * 25)
            )
            heat_score = min(100, max(0, heat_score))  # 限制在0-100之间
            
            # 确定趋势方向
            old_heat = keyword.heat_score
            if heat_score > old_heat * 1.1:
                trend_direction = "up"
            elif heat_score < old_heat * 0.9:
                trend_direction = "down"
            else:
                trend_direction = "stable"
            
            # 更新关键词信息
            keyword.heat_score = heat_score
            keyword.trend_direction = trend_direction
            keyword.related_notes_count = notes_count
            keyword.avg_engagement = search_data.get("avg_engagement", 0)
            keyword.last_crawl_at = datetime.utcnow()
            keyword.updated_at = datetime.utcnow()
            
            # 记录热度历史
            history = MetricHistory(
                entity_type="keyword",
                entity_id=keyword_text,
                metric_name="heat_score",
                metric_value=heat_score
            )
            db.add(history)
            
            # 处理热门笔记
            hot_notes = search_data.get("notes", [])[:10]  # 只取前10条
            
            # 清除旧的关键词笔记关联
            db.query(KeywordNote).filter(KeywordNote.keyword_id == keyword.id).delete()
            
            # 创建新的关键词笔记关联
            for note_data in hot_notes:
                note_id = note_data.get("note_id")
                
                # 检查笔记是否已存在
                note = db.query(Note).filter(Note.note_id == note_id).first()
                
                if not note:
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
                        account_id=note_data.get("account_id", ""),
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
                    db.flush()  # 确保note.id已生成
                
                # 创建关键词笔记关联
                engagement_score = int((
                    note_data.get("like_count", 0) * 0.5 + 
                    note_data.get("comment_count", 0) * 0.3 + 
                    note_data.get("collect_count", 0) * 0.2
                ) * 100)
                
                keyword_note = KeywordNote(
                    keyword_id=keyword.id,
                    note_id=note_id,
                    title=note_data.get("title"),
                    author_nickname=note_data.get("author_nickname"),
                    publish_time=note_data.get("publish_time"),
                    engagement_score=engagement_score,
                    content_summary=note_data.get("content_text", "")[:200] if note_data.get("content_text") else None
                )
                db.add(keyword_note)
            
            # 提交所有变更
            db.commit()
            
            # 更新监控任务状态
            task = db.query(MonitorTask).filter(
                MonitorTask.user_id == user_id,
                MonitorTask.task_type == "keyword",
                MonitorTask.target_id == keyword_text
            ).first()
            
            if task:
                task.last_run_at = datetime.utcnow()
                task.next_run_at = datetime.utcnow() + timedelta(hours=task.frequency)
                task.status = "active"
                db.commit()
            
            return {
                "status": "success",
                "keyword": keyword_text,
                "heat_score": heat_score,
                "trend_direction": trend_direction,
                "notes_count": notes_count,
                "message": "关键词数据爬取成功"
            }
        
        except Exception as e:
            return {"status": "error", "message": f"爬取失败: {str(e)}"}
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.keyword.update_all_keywords_heat")
def update_all_keywords_heat():
    """更新所有关键词的热度"""
    db = SessionLocal()
    try:
        # 获取所有活跃的关键词监控任务
        tasks = db.query(MonitorTask).filter(
            MonitorTask.task_type == "keyword",
            MonitorTask.status == "active",
            MonitorTask.next_run_at <= datetime.utcnow()
        ).all()
        
        for task in tasks:
            # 对每个任务异步执行爬取
            crawl_keyword.delay(
                keyword_text=task.target_id,
                user_id=task.user_id
            )
        
        return {
            "status": "success",
            "message": f"已安排{len(tasks)}个关键词更新任务"
        }
    
    finally:
        db.close()

@celery_app.task(name="api.tasks.keyword.delete_keyword")
def delete_keyword(keyword_text: str, user_id: int):
    """删除关键词和相关数据"""
    db = SessionLocal()
    try:
        # 获取关键词
        keyword = db.query(Keyword).filter(
            Keyword.keyword == keyword_text,
            Keyword.user_id == user_id
        ).first()
        
        if not keyword:
            return {"status": "error", "message": "关键词不存在"}
        
        # 删除关键词笔记关联
        db.query(KeywordNote).filter(KeywordNote.keyword_id == keyword.id).delete()
        
        # 删除相关的监控任务
        db.query(MonitorTask).filter(
            MonitorTask.target_id == keyword_text,
            MonitorTask.task_type == "keyword",
            MonitorTask.user_id == user_id
        ).delete()
        
        # 删除相关的指标历史
        db.query(MetricHistory).filter(
            MetricHistory.entity_type == "keyword",
            MetricHistory.entity_id == keyword_text
        ).delete()
        
        # 删除关键词
        db.delete(keyword)
        
        # 提交所有变更
        db.commit()
        
        return {
            "status": "success",
            "message": "关键词及相关数据已删除"
        }
    
    finally:
        db.close() 