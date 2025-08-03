import asyncio
import json
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func

from ..models import User, Account, Note, UserBehavior, CompetitorRecommendation, ContentAnalysis
from ..cache import get_async_redis_client
from .data_collector_simple import DataCollector
import logging

logger = logging.getLogger(__name__)

class RecommendationService:
    def __init__(self):
        self.redis_client = None
        self.data_collector = DataCollector()
        
    async def _get_redis_client(self):
        """获取Redis客户端"""
        if self.redis_client is None:
            self.redis_client = await get_async_redis_client()
        return self.redis_client
        
    async def get_dashboard_recommendations(self, user_id: int, db: Session) -> Dict:
        """获取仪表盘推荐内容"""
        try:
            # 检查缓存
            cache_key = f"dashboard_recommendations:{user_id}"
            redis_client = await self._get_redis_client()
            cached_data = await redis_client.get(cache_key)
            if cached_data:
                return json.loads(cached_data)
            
            user = db.query(User).filter(User.id == user_id).first()
            if not user:
                return {"error": "用户不存在"}
            
            # 获取用户的监控账号
            user_accounts = db.query(Account).filter(Account.user_id == user_id).all()
            
            # 生成推荐内容
            recommendations = {
                "competitor_suggestions": await self._get_competitor_suggestions(user, user_accounts, db),
                "trending_topics": await self._get_trending_topics_for_user(user, db),
                "content_opportunities": await self._get_content_opportunities(user, user_accounts, db),
                "performance_insights": await self._get_performance_insights(user_accounts, db),
                "action_items": await self._get_action_items(user, user_accounts, db),
                "generated_at": datetime.utcnow().isoformat()
            }
            
            # 缓存结果（30分钟）
            redis_client = await self._get_redis_client()
            await redis_client.setex(
                cache_key, 
                1800, 
                json.dumps(recommendations, ensure_ascii=False, default=str)
            )
            
            return recommendations
            
        except Exception as e:
            logger.error(f"获取仪表盘推荐失败: {e}")
            return {"error": str(e)}
    
    async def _get_competitor_suggestions(self, user: User, user_accounts: List[Account], db: Session) -> List[Dict]:
        """获取竞品建议"""
        try:
            # 基于用户画像生成竞品建议
            user_profile = {
                "user_id": user.id,
                "user_type": user.user_type,
                "preferred_categories": user.preferred_categories or ["生活"],
                "follower_range": self._estimate_user_follower_range(user_accounts),
                "content_style": self._analyze_user_content_style(user_accounts, db)
            }
            
            # 获取推荐账号
            async with self.data_collector as collector:
                recommendations = await collector.get_competitor_recommendations(user_profile, limit=5)
            
            # 过滤已监控的账号
            monitored_account_ids = {acc.account_id for acc in user_accounts}
            filtered_recommendations = [
                rec for rec in recommendations 
                if rec["account_id"] not in monitored_account_ids
            ]
            
            return filtered_recommendations[:3]  # 返回前3个
            
        except Exception as e:
            logger.error(f"获取竞品建议失败: {e}")
            return []
    
    async def _get_trending_topics_for_user(self, user: User, db: Session) -> List[Dict]:
        """获取用户相关的热门话题"""
        try:
            # 获取全部热门话题
            async with self.data_collector as collector:
                all_trending = await collector.collect_trending_keywords(limit=50)
            
            # 根据用户偏好过滤
            user_categories = user.preferred_categories or ["生活"]
            relevant_topics = []
            
            for topic in all_trending:
                if topic.get("category") in user_categories:
                    relevant_topics.append({
                        "keyword": topic["keyword"],
                        "heat_score": topic["heat_score"],
                        "trend_direction": topic["trend_direction"],
                        "opportunity_score": self._calculate_opportunity_score(topic),
                        "suggested_angle": self._suggest_content_angle(topic, user.user_type)
                    })
            
            # 按机会分数排序
            relevant_topics.sort(key=lambda x: x["opportunity_score"], reverse=True)
            return relevant_topics[:5]
            
        except Exception as e:
            logger.error(f"获取热门话题失败: {e}")
            return []
    
    async def _get_content_opportunities(self, user: User, user_accounts: List[Account], db: Session) -> List[Dict]:
        """获取内容机会"""
        try:
            opportunities = []
            
            # 分析竞品内容表现
            for account in user_accounts[:3]:  # 分析前3个监控账号
                recent_notes = db.query(Note).filter(
                    and_(
                        Note.account_id == account.account_id,
                        Note.publish_time >= datetime.utcnow() - timedelta(days=7)
                    )
                ).order_by(desc(Note.engagement_rate)).limit(5).all()
                
                for note in recent_notes:
                    if note.engagement_rate > 0.05:  # 互动率大于5%
                        opportunity = {
                            "type": "high_engagement_content",
                            "title": f"学习高互动内容：{note.title[:30]}...",
                            "description": f"该内容互动率达{note.engagement_rate:.2%}，值得学习",
                            "source_account": account.nickname,
                            "engagement_rate": note.engagement_rate,
                            "suggested_action": "分析内容要素，创作类似主题",
                            "priority": "high" if note.engagement_rate > 0.08 else "medium"
                        }
                        opportunities.append(opportunity)
            
            # 添加时间机会
            current_hour = datetime.now().hour
            if 19 <= current_hour <= 22:
                opportunities.append({
                    "type": "timing_opportunity",
                    "title": "黄金发布时间",
                    "description": "当前是用户活跃高峰期，适合发布内容",
                    "suggested_action": "准备并发布新内容",
                    "priority": "high"
                })
            
            # 按优先级排序
            priority_order = {"high": 3, "medium": 2, "low": 1}
            opportunities.sort(key=lambda x: priority_order.get(x["priority"], 0), reverse=True)
            
            return opportunities[:5]
            
        except Exception as e:
            logger.error(f"获取内容机会失败: {e}")
            return []
    
    async def _get_performance_insights(self, user_accounts: List[Account], db: Session) -> Dict:
        """获取表现洞察"""
        try:
            if not user_accounts:
                return {"message": "暂无监控账号数据"}
            
            insights = {
                "growth_trend": "stable",
                "top_performer": None,
                "improvement_areas": [],
                "benchmarks": {}
            }
            
            # 分析账号增长趋势
            total_followers = sum(acc.follower_count for acc in user_accounts)
            avg_engagement = sum(self._get_account_avg_engagement(acc, db) for acc in user_accounts) / len(user_accounts)
            
            # 找出表现最好的账号
            best_account = max(user_accounts, key=lambda acc: self._get_account_avg_engagement(acc, db))
            insights["top_performer"] = {
                "nickname": best_account.nickname,
                "engagement_rate": self._get_account_avg_engagement(best_account, db),
                "follower_count": best_account.follower_count
            }
            
            # 改进建议
            if avg_engagement < 0.03:
                insights["improvement_areas"].append("提升内容互动率")
            if total_followers < 10000:
                insights["improvement_areas"].append("增加粉丝增长")
            
            # 行业基准
            insights["benchmarks"] = {
                "industry_avg_engagement": 0.045,
                "your_avg_engagement": avg_engagement,
                "performance_vs_industry": "above" if avg_engagement > 0.045 else "below"
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"获取表现洞察失败: {e}")
            return {"error": str(e)}
    
    async def _get_action_items(self, user: User, user_accounts: List[Account], db: Session) -> List[Dict]:
        """获取行动建议"""
        try:
            action_items = []
            
            # 检查是否需要添加更多监控账号
            if len(user_accounts) < 3:
                action_items.append({
                    "type": "add_competitors",
                    "title": "添加更多竞品监控",
                    "description": f"当前监控{len(user_accounts)}个账号，建议至少监控3个竞品",
                    "priority": "medium",
                    "estimated_time": "5分钟"
                })
            
            # 检查数据更新时间
            outdated_accounts = [
                acc for acc in user_accounts 
                if not acc.last_crawl_at or 
                (datetime.utcnow() - acc.last_crawl_at).total_seconds() > 86400
            ]
            
            if outdated_accounts:
                action_items.append({
                    "type": "update_data",
                    "title": "更新账号数据",
                    "description": f"有{len(outdated_accounts)}个账号数据需要更新",
                    "priority": "high",
                    "estimated_time": "2分钟"
                })
            
            # 检查是否有新的爆文可以分析
            recent_viral_notes = db.query(Note).filter(
                and_(
                    Note.account_id.in_([acc.account_id for acc in user_accounts]),
                    Note.engagement_rate > 0.06,
                    Note.publish_time >= datetime.utcnow() - timedelta(days=3)
                )
            ).limit(3).all()
            
            if recent_viral_notes:
                action_items.append({
                    "type": "analyze_viral_content",
                    "title": "分析竞品爆文",
                    "description": f"发现{len(recent_viral_notes)}条高互动内容，建议深入分析",
                    "priority": "high",
                    "estimated_time": "10分钟"
                })
            
            # 内容发布提醒
            current_hour = datetime.now().hour
            if 8 <= current_hour <= 10 or 19 <= current_hour <= 21:
                action_items.append({
                    "type": "content_timing",
                    "title": "最佳发布时间",
                    "description": "当前是内容发布的黄金时间段",
                    "priority": "medium",
                    "estimated_time": "即时"
                })
            
            return action_items
            
        except Exception as e:
            logger.error(f"获取行动建议失败: {e}")
            return []
    
    def _estimate_user_follower_range(self, user_accounts: List[Account]) -> List[int]:
        """估算用户粉丝范围"""
        if not user_accounts:
            return [1000, 10000]
        
        avg_followers = sum(acc.follower_count for acc in user_accounts) / len(user_accounts)
        
        if avg_followers < 5000:
            return [1000, 10000]
        elif avg_followers < 20000:
            return [5000, 50000]
        else:
            return [20000, 100000]
    
    def _analyze_user_content_style(self, user_accounts: List[Account], db: Session) -> str:
        """分析用户内容风格"""
        if not user_accounts:
            return "生活分享"
        
        # 简单的内容风格分析
        content_types = []
        for account in user_accounts:
            recent_notes = db.query(Note).filter(
                and_(
                    Note.account_id == account.account_id,
                    Note.publish_time >= datetime.utcnow() - timedelta(days=30)
                )
            ).limit(10).all()
            
            for note in recent_notes:
                if note.content_type:
                    content_types.append(note.content_type)
        
        if not content_types:
            return "生活分享"
        
        # 返回最常见的内容类型
        from collections import Counter
        most_common = Counter(content_types).most_common(1)
        return most_common[0][0] if most_common else "生活分享"
    
    def _calculate_opportunity_score(self, topic: Dict) -> float:
        """计算话题机会分数"""
        heat_score = topic.get("heat_score", 0) / 100.0
        trend_bonus = 0.2 if topic.get("trend_direction") == "上升" else 0.0
        engagement_score = min(1.0, topic.get("avg_engagement", 0) * 20)
        
        return heat_score * 0.5 + engagement_score * 0.3 + trend_bonus
    
    def _suggest_content_angle(self, topic: Dict, user_type: str) -> str:
        """建议内容角度"""
        keyword = topic["keyword"]
        
        if user_type == "creator":
            angles = [
                f"分享我的{keyword}经验",
                f"{keyword}新手指南",
                f"关于{keyword}的那些事",
                f"我的{keyword}心得体会"
            ]
        else:
            angles = [
                f"{keyword}完全攻略",
                f"{keyword}专业分析",
                f"{keyword}深度解读",
                f"{keyword}实用技巧"
            ]
        
        return random.choice(angles)
    
    def _get_account_avg_engagement(self, account: Account, db: Session) -> float:
        """获取账号平均互动率"""
        recent_notes = db.query(Note).filter(
            and_(
                Note.account_id == account.account_id,
                Note.publish_time >= datetime.utcnow() - timedelta(days=30)
            )
        ).all()
        
        if not recent_notes:
            return 0.0
        
        total_engagement = sum(note.engagement_rate for note in recent_notes)
        return total_engagement / len(recent_notes)
    
    async def save_user_recommendation_feedback(self, user_id: int, recommendation_id: str, 
                                              feedback: str, db: Session) -> bool:
        """保存用户对推荐的反馈"""
        try:
            user_behavior = UserBehavior(
                user_id=user_id,
                action_type="recommendation_feedback",
                target_id=recommendation_id,
                metadata={
                    "feedback": feedback,
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
            db.add(user_behavior)
            db.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"保存推荐反馈失败: {e}")
            db.rollback()
            return False
    
    async def get_personalized_insights(self, user_id: int, db: Session) -> Dict:
        """获取个性化洞察"""
        try:
            # 分析用户行为模式
            user_behaviors = db.query(UserBehavior).filter(
                and_(
                    UserBehavior.user_id == user_id,
                    UserBehavior.created_at >= datetime.utcnow() - timedelta(days=30)
                )
            ).all()
            
            insights = {
                "usage_pattern": self._analyze_usage_pattern(user_behaviors),
                "preferred_features": self._analyze_preferred_features(user_behaviors),
                "engagement_level": self._calculate_engagement_level(user_behaviors),
                "suggestions": self._generate_usage_suggestions(user_behaviors)
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"获取个性化洞察失败: {e}")
            return {"error": str(e)}
    
    def _analyze_usage_pattern(self, behaviors: List[UserBehavior]) -> Dict:
        """分析使用模式"""
        if not behaviors:
            return {"pattern": "new_user", "description": "新用户，使用数据不足"}
        
        # 分析使用时间分布
        hours = [behavior.created_at.hour for behavior in behaviors]
        from collections import Counter
        hour_distribution = Counter(hours)
        
        peak_hour = hour_distribution.most_common(1)[0][0] if hour_distribution else 12
        
        # 分析使用频率
        days_active = len(set(behavior.created_at.date() for behavior in behaviors))
        avg_daily_actions = len(behaviors) / max(1, days_active)
        
        if avg_daily_actions > 10:
            pattern = "power_user"
        elif avg_daily_actions > 3:
            pattern = "regular_user"
        else:
            pattern = "casual_user"
        
        return {
            "pattern": pattern,
            "peak_hour": peak_hour,
            "avg_daily_actions": round(avg_daily_actions, 1),
            "days_active": days_active
        }
    
    def _analyze_preferred_features(self, behaviors: List[UserBehavior]) -> List[str]:
        """分析偏好功能"""
        if not behaviors:
            return []
        
        from collections import Counter
        action_counts = Counter(behavior.action_type for behavior in behaviors)
        
        return [action for action, count in action_counts.most_common(3)]
    
    def _calculate_engagement_level(self, behaviors: List[UserBehavior]) -> str:
        """计算参与度等级"""
        if not behaviors:
            return "low"
        
        recent_behaviors = [
            b for b in behaviors 
            if (datetime.utcnow() - b.created_at).days <= 7
        ]
        
        if len(recent_behaviors) > 20:
            return "high"
        elif len(recent_behaviors) > 5:
            return "medium"
        else:
            return "low"
    
    def _generate_usage_suggestions(self, behaviors: List[UserBehavior]) -> List[str]:
        """生成使用建议"""
        suggestions = []
        
        if not behaviors:
            suggestions.append("开始添加第一个竞品账号进行监控")
            suggestions.append("探索热门关键词功能")
            return suggestions
        
        action_types = [b.action_type for b in behaviors]
        
        if "analyze_note" not in action_types:
            suggestions.append("尝试使用AI分析功能，深入了解爆文要素")
        
        if "export_data" not in action_types:
            suggestions.append("导出数据制作专属分析报告")
        
        if len(set(action_types)) < 3:
            suggestions.append("探索更多功能，获得全面的数据洞察")
        
        return suggestions
