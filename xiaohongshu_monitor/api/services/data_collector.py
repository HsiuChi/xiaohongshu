import asyncio
import aiohttp
import random
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
import logging

from ..config import settings
from ..models import Account, Note, MetricHistory, Keyword
from ..cache import get_async_redis_client
from .proxy_manager import ProxyManager

logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self):
        self.redis_client = None
        self.proxy_manager = ProxyManager()
        self.session = None
        self.rate_limiter = {}
        
    async def _get_redis_client(self):
        """获取Redis客户端"""
        if self.redis_client is None:
            self.redis_client = await get_async_redis_client()
        return self.redis_client
        
    async def __aenter__(self):
        connector = aiohttp.TCPConnector(limit=settings.SCRAPER_CONCURRENT_REQUESTS)
        self.session = aiohttp.ClientSession(connector=connector)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def _get_headers(self) -> Dict[str, str]:
        """获取随机请求头"""
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:89.0) Gecko/20100101 Firefox/89.0"
        ]
        
        return {
            "User-Agent": random.choice(user_agents),
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
    
    async def _rate_limit(self, key: str):
        """简单的速率限制"""
        now = datetime.now()
        if key in self.rate_limiter:
            last_request = self.rate_limiter[key]
            time_diff = (now - last_request).total_seconds()
            if time_diff < settings.SCRAPER_REQUEST_DELAY:
                await asyncio.sleep(settings.SCRAPER_REQUEST_DELAY - time_diff)
        
        self.rate_limiter[key] = now
    
    async def collect_account_data(self, account_id: str, db: Session) -> Dict:
        """采集账号基础数据"""
        await self._rate_limit(f"account_{account_id}")
        
        try:
            # 尝试从缓存获取
            cache_key = f"account_data:{account_id}"
            cached_data = await self.redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            
            # 模拟数据采集（实际项目中替换为真实的爬虫逻辑）
            account_data = await self._scrape_account_basic_info(account_id)
            
            if account_data:
                # 缓存数据
                await self.redis_client.setex(
                    cache_key, 
                    settings.CACHE_TTL_SECONDS, 
                    json.dumps(account_data, ensure_ascii=False)
                )
                
                # 更新数据库
                await self._update_account_in_db(account_id, account_data, db)
                
                return account_data
            
            return {"error": "无法获取账号数据"}
            
        except Exception as e:
            logger.error(f"采集账号数据失败 {account_id}: {e}")
            return {"error": str(e)}
    
    async def _scrape_account_basic_info(self, account_id: str) -> Optional[Dict]:
        """爬取账号基础信息（模拟实现）"""
        try:
            # 这里是模拟数据，实际项目中需要实现真实的爬虫逻辑
            # 可以使用playwright、selenium等工具
            
            # 模拟API调用或网页爬取
            proxy = await self.proxy_manager.get_proxy() if settings.USE_PROXY else None
            headers = self._get_headers()
            
            # 模拟数据返回
            base_follower = random.randint(1000, 100000)
            engagement_rate = random.uniform(0.02, 0.08)
            
            return {
                "account_id": account_id,
                "nickname": f"用户_{account_id[-6:]}",
                "follower_count": base_follower + random.randint(-100, 500),
                "following_count": random.randint(100, 2000),
                "notes_count": random.randint(50, 1000),
                "total_likes": random.randint(base_follower * 10, base_follower * 50),
                "avg_engagement_rate": engagement_rate,
                "last_post_time": datetime.now() - timedelta(hours=random.randint(1, 72)),
                "avatar_url": f"https://example.com/avatar_{account_id}.jpg",
                "bio": f"这是账号 {account_id} 的简介",
                "verified": random.choice([True, False]),
                "category": random.choice(["美妆", "穿搭", "美食", "旅行", "生活"])
            }
            
        except Exception as e:
            logger.error(f"爬取账号信息失败: {e}")
            return None
    
    async def _update_account_in_db(self, account_id: str, data: Dict, db: Session):
        """更新数据库中的账号信息"""
        try:
            account = db.query(Account).filter(Account.account_id == account_id).first()
            if account:
                # 记录历史数据
                if account.follower_count != data.get("follower_count"):
                    metric_history = MetricHistory(
                        entity_type="account",
                        entity_id=account_id,
                        metric_name="follower_count",
                        metric_value=data.get("follower_count"),
                        recorded_at=datetime.utcnow()
                    )
                    db.add(metric_history)
                
                # 更新账号信息
                account.nickname = data.get("nickname", account.nickname)
                account.follower_count = data.get("follower_count", account.follower_count)
                account.following_count = data.get("following_count", account.following_count)
                account.notes_count = data.get("notes_count", account.notes_count)
                account.total_likes = data.get("total_likes", account.total_likes)
                account.avatar_url = data.get("avatar_url", account.avatar_url)
                account.last_crawl_at = datetime.utcnow()
                account.crawl_status = "completed"
                
                db.commit()
                
        except Exception as e:
            logger.error(f"更新账号数据库失败: {e}")
            db.rollback()
    
    async def collect_account_notes(self, account_id: str, limit: int = 20, db: Session = None) -> List[Dict]:
        """采集账号最新笔记"""
        await self._rate_limit(f"notes_{account_id}")
        
        try:
            # 尝试从缓存获取
            cache_key = f"account_notes:{account_id}:{limit}"
            cached_data = await self.redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            
            # 模拟笔记数据采集
            notes_data = await self._scrape_account_notes(account_id, limit)
            
            if notes_data:
                # 缓存数据（较短时间）
                await self.redis_client.setex(
                    cache_key, 
                    1800,  # 30分钟
                    json.dumps(notes_data, ensure_ascii=False, default=str)
                )
                
                # 更新数据库
                if db:
                    await self._update_notes_in_db(notes_data, db)
                
                return notes_data
            
            return []
            
        except Exception as e:
            logger.error(f"采集笔记数据失败 {account_id}: {e}")
            return []
    
    async def _scrape_account_notes(self, account_id: str, limit: int) -> List[Dict]:
        """爬取账号笔记（模拟实现）"""
        try:
            notes = []
            for i in range(min(limit, 20)):
                note_id = f"{account_id}_note_{i+1}"
                base_likes = random.randint(100, 10000)
                views = base_likes * random.randint(10, 100)
                
                note_data = {
                    "note_id": note_id,
                    "account_id": account_id,
                    "title": f"笔记标题 {i+1} - 分享生活中的美好时光",
                    "content_text": f"这是笔记 {i+1} 的内容，包含了丰富的生活分享和实用建议...",
                    "content_type": random.choice(["图文", "视频", "直播"]),
                    "publish_time": datetime.now() - timedelta(days=random.randint(0, 30)),
                    "view_count": views,
                    "like_count": base_likes,
                    "comment_count": random.randint(10, base_likes // 10),
                    "share_count": random.randint(5, base_likes // 20),
                    "collect_count": random.randint(20, base_likes // 5),
                    "engagement_rate": (base_likes + random.randint(10, base_likes // 10)) / views,
                    "tags": random.sample(["生活", "美食", "旅行", "穿搭", "美妆", "健身"], k=random.randint(2, 4)),
                    "images": [f"https://example.com/image_{note_id}_{j}.jpg" for j in range(random.randint(1, 9))],
                    "video_url": f"https://example.com/video_{note_id}.mp4" if random.choice([True, False]) else None
                }
                notes.append(note_data)
            
            return notes
            
        except Exception as e:
            logger.error(f"爬取笔记失败: {e}")
            return []
    
    async def _update_notes_in_db(self, notes_data: List[Dict], db: Session):
        """更新数据库中的笔记信息"""
        try:
            for note_data in notes_data:
                existing_note = db.query(Note).filter(Note.note_id == note_data["note_id"]).first()
                
                if existing_note:
                    # 记录指标变化
                    if existing_note.like_count != note_data.get("like_count"):
                        metric_history = MetricHistory(
                            entity_type="note",
                            entity_id=note_data["note_id"],
                            metric_name="like_count",
                            metric_value=note_data.get("like_count"),
                            recorded_at=datetime.utcnow()
                        )
                        db.add(metric_history)
                    
                    # 更新笔记数据
                    existing_note.view_count = note_data.get("view_count", existing_note.view_count)
                    existing_note.like_count = note_data.get("like_count", existing_note.like_count)
                    existing_note.comment_count = note_data.get("comment_count", existing_note.comment_count)
                    existing_note.share_count = note_data.get("share_count", existing_note.share_count)
                    existing_note.collect_count = note_data.get("collect_count", existing_note.collect_count)
                    existing_note.engagement_rate = note_data.get("engagement_rate", existing_note.engagement_rate)
                    existing_note.updated_at = datetime.utcnow()
                else:
                    # 创建新笔记
                    new_note = Note(
                        note_id=note_data["note_id"],
                        account_id=note_data["account_id"],
                        title=note_data.get("title"),
                        content_text=note_data.get("content_text"),
                        content_type=note_data.get("content_type"),
                        publish_time=note_data.get("publish_time"),
                        view_count=note_data.get("view_count", 0),
                        like_count=note_data.get("like_count", 0),
                        comment_count=note_data.get("comment_count", 0),
                        share_count=note_data.get("share_count", 0),
                        collect_count=note_data.get("collect_count", 0),
                        engagement_rate=note_data.get("engagement_rate", 0.0)
                    )
                    db.add(new_note)
            
            db.commit()
            
        except Exception as e:
            logger.error(f"更新笔记数据库失败: {e}")
            db.rollback()
    
    async def collect_trending_keywords(self, limit: int = 50) -> List[Dict]:
        """采集热门关键词"""
        try:
            # 尝试从缓存获取
            cache_key = f"trending_keywords:{limit}"
            cached_data = await self.redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            
            # 模拟热门关键词采集
            keywords_data = await self._scrape_trending_keywords(limit)
            
            if keywords_data:
                # 缓存数据（1小时）
                await self.redis_client.setex(
                    cache_key, 
                    3600,
                    json.dumps(keywords_data, ensure_ascii=False)
                )
                
                return keywords_data
            
            return []
            
        except Exception as e:
            logger.error(f"采集热门关键词失败: {e}")
            return []
    
    async def _scrape_trending_keywords(self, limit: int) -> List[Dict]:
        """爬取热门关键词（模拟实现）"""
        try:
            # 模拟热门关键词数据
            base_keywords = [
                "秋冬穿搭", "护肤心得", "美食探店", "旅行攻略", "居家好物",
                "减肥日记", "化妆教程", "读书分享", "健身打卡", "宠物日常",
                "学习方法", "职场穿搭", "美甲设计", "发型推荐", "家居装修",
                "摄影技巧", "烘焙教程", "瑜伽练习", "音乐推荐", "电影分享"
            ]
            
            keywords = []
            for i, keyword in enumerate(base_keywords[:limit]):
                heat_score = random.randint(60, 100)
                trend_direction = random.choice(["上升", "下降", "平稳"])
                
                keyword_data = {
                    "keyword": keyword,
                    "heat_score": heat_score,
                    "trend_direction": trend_direction,
                    "related_notes_count": random.randint(1000, 50000),
                    "avg_engagement": random.uniform(0.02, 0.08),
                    "growth_rate": random.uniform(-0.2, 0.5),
                    "category": random.choice(["美妆", "穿搭", "美食", "旅行", "生活", "学习"]),
                    "updated_at": datetime.now()
                }
                keywords.append(keyword_data)
            
            # 按热度排序
            keywords.sort(key=lambda x: x["heat_score"], reverse=True)
            return keywords
            
        except Exception as e:
            logger.error(f"爬取热门关键词失败: {e}")
            return []
    
    async def get_competitor_recommendations(self, user_profile: Dict, limit: int = 10) -> List[Dict]:
        """获取竞品推荐"""
        try:
            # 基于用户画像生成推荐
            categories = user_profile.get("preferred_categories", ["生活"])
            follower_range = user_profile.get("follower_range", [1000, 50000])
            
            recommendations = []
            for i in range(limit):
                account_id = f"rec_account_{i+1}"
                follower_count = random.randint(follower_range[0], follower_range[1])
                
                recommendation = {
                    "account_id": account_id,
                    "nickname": f"推荐账号_{i+1}",
                    "follower_count": follower_count,
                    "category": random.choice(categories),
                    "avg_engagement_rate": random.uniform(0.03, 0.07),
                    "similarity_score": random.uniform(0.6, 0.9),
                    "recommendation_reason": f"与您的内容风格相似度{random.randint(70, 90)}%",
                    "recent_growth_rate": random.uniform(-0.1, 0.3),
                    "post_frequency": random.randint(3, 15),
                    "avatar_url": f"https://example.com/avatar_{account_id}.jpg"
                }
                recommendations.append(recommendation)
            
            # 按相似度排序
            recommendations.sort(key=lambda x: x["similarity_score"], reverse=True)
            return recommendations
            
        except Exception as e:
            logger.error(f"获取竞品推荐失败: {e}")
            return []
