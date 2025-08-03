"""
简化版数据收集器，用于快速启动项目
"""
import asyncio
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class DataCollector:
    def __init__(self):
        self.session = None
        
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def get_competitor_recommendations(self, user_profile: Dict, limit: int = 5) -> List[Dict]:
        """获取竞品推荐（模拟数据）"""
        # 返回模拟的竞品推荐数据
        mock_recommendations = [
            {
                "account_id": f"mock_account_{i}",
                "nickname": f"推荐账号{i}",
                "avatar_url": "https://via.placeholder.com/50",
                "follower_count": random.randint(10000, 100000),
                "avg_engagement_rate": random.uniform(0.02, 0.08),
                "category": random.choice(user_profile.get('preferred_categories', ['生活'])),
                "recommendation_reason": f"与您的内容风格相似度{random.randint(75, 95)}%"
            }
            for i in range(1, limit + 1)
        ]
        return mock_recommendations
    
    async def collect_trending_keywords(self, limit: int = 20) -> List[Dict]:
        """收集热门关键词（模拟数据）"""
        mock_keywords = [
            {
                "keyword": f"热门话题{i}",
                "heat_score": random.randint(60, 100),
                "trend_direction": random.choice(["上升", "稳定", "下降"]),
                "category": random.choice(["生活", "美食", "旅行", "时尚", "科技"]),
                "avg_engagement": random.uniform(0.03, 0.07)
            }
            for i in range(1, limit + 1)
        ]
        return mock_keywords
    
    async def collect_account_basic_info(self, account_url: str) -> Dict:
        """收集账号基础信息（模拟数据）"""
        account_id = account_url.split('/')[-1] if '/' in account_url else account_url
        return {
            "account_id": account_id,
            "nickname": f"用户_{account_id[:8]}",
            "avatar_url": "https://via.placeholder.com/100",
            "follower_count": random.randint(1000, 50000),
            "following_count": random.randint(100, 2000),
            "notes_count": random.randint(50, 500),
            "total_likes": random.randint(5000, 100000),
            "description": "这是一个模拟的用户描述"
        }
    
    async def collect_account_notes(self, account_id: str, limit: int = 30) -> List[Dict]:
        """收集账号笔记（模拟数据）"""
        mock_notes = []
        for i in range(limit):
            publish_time = datetime.now() - timedelta(days=random.randint(1, 30))
            like_count = random.randint(100, 5000)
            comment_count = random.randint(10, 500)
            share_count = random.randint(5, 100)
            view_count = random.randint(1000, 20000)
            
            mock_notes.append({
                "note_id": f"{account_id}_note_{i}",
                "title": f"笔记标题{i}",
                "content_text": f"这是笔记{i}的内容，包含了一些有趣的分享...",
                "content_type": random.choice(["图文", "视频"]),
                "publish_time": publish_time,
                "view_count": view_count,
                "like_count": like_count,
                "comment_count": comment_count,
                "share_count": share_count,
                "collect_count": random.randint(10, 200),
                "engagement_rate": (like_count + comment_count + share_count) / max(view_count, 1)
            })
        
        return mock_notes
    
    async def collect_keyword_notes(self, keyword: str, limit: int = 20) -> List[Dict]:
        """收集关键词相关笔记（模拟数据）"""
        mock_notes = []
        for i in range(limit):
            mock_notes.append({
                "note_id": f"keyword_{keyword}_note_{i}",
                "title": f"关于{keyword}的分享{i}",
                "author_nickname": f"用户{i}",
                "publish_time": datetime.now() - timedelta(days=random.randint(1, 7)),
                "engagement_score": random.randint(100, 1000),
                "content_summary": f"这是关于{keyword}的精彩内容分享..."
            })
        
        return mock_notes