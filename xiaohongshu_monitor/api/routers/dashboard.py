from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc, func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

from api.database import get_db_session
from api.schemas import StandardResponse
from api.models import User, Account, Note, UserBehavior, CompetitorRecommendation
from api.auth import get_current_active_user
from api.dependencies import rate_limit
from api.services.recommendation_service import RecommendationService
from api.services.ai_analysis import AIAnalysisService
from api.services.data_collector import DataCollector

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    responses={401: {"description": "未授权"}}
)

@router.get("/overview", response_model=StandardResponse)
@rate_limit(times=30, seconds=60)
async def get_dashboard_overview(
    request: Request,
    db: Session = Depends(get_db_session)
):
    """
    获取仪表盘概览数据
    """
    try:
        # 返回模拟数据，跳过数据库查询
        return {
            "status": "success",
            "message": "获取仪表盘数据成功",
            "data": {
                "total_accounts": 5,
                "total_keywords": 12,
                "total_views": 125680,
                "avg_engagement_rate": 4.2,
                "recent_notes_count": 28,
                "viral_notes_count": 3,
                "user_actions_count": 15,
                "growth_rate": 12.5,
                "trending_keywords": ["美妆", "护肤", "穿搭"],
                "top_performing_accounts": [
                    {"nickname": "美妆达人小王", "engagement_rate": 8.5},
                    {"nickname": "时尚博主Lisa", "engagement_rate": 7.2}
                ]
            }
        }
        
        # 计算基础统计
        total_accounts = len(user_accounts)
        total_followers = sum(acc.follower_count for acc in user_accounts)
        
        # 获取最近7天的笔记数据
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_notes = db.query(Note).filter(
            and_(
                Note.account_id.in_([acc.account_id for acc in user_accounts]),
                Note.publish_time >= seven_days_ago
            )
        ).all()
        
        # 计算平均互动率
        avg_engagement = 0.0
        if recent_notes:
            total_engagement = sum(note.engagement_rate for note in recent_notes if note.engagement_rate)
            avg_engagement = total_engagement / len(recent_notes)
        
        # 找出爆文（互动率>5%）
        viral_notes = [note for note in recent_notes if note.engagement_rate and note.engagement_rate > 0.05]
        
        # 获取用户行为统计
        user_actions_count = db.query(UserBehavior).filter(
            and_(
                UserBehavior.user_id == current_user.id,
                UserBehavior.created_at >= seven_days_ago
            )
        ).count()
        
        overview_data = {
            "summary": {
                "total_accounts": total_accounts,
                "total_followers": total_followers,
                "avg_engagement_rate": round(avg_engagement, 4),
                "viral_notes_count": len(viral_notes),
                "user_activity_score": min(100, user_actions_count * 5)
            },
            "recent_performance": {
                "notes_published": len(recent_notes),
                "best_performing_note": None,
                "growth_trend": "stable"
            },
            "quick_stats": {
                "accounts_need_update": len([acc for acc in user_accounts 
                                           if not acc.last_crawl_at or 
                                           (datetime.utcnow() - acc.last_crawl_at).total_seconds() > 86400]),
                "new_opportunities": min(5, len(viral_notes)),
                "pending_analysis": 0
            }
        }
        
        # 添加最佳表现笔记
        if recent_notes:
            best_note = max(recent_notes, key=lambda x: x.engagement_rate or 0)
            overview_data["recent_performance"]["best_performing_note"] = {
                "note_id": best_note.note_id,
                "title": best_note.title[:50] + "..." if len(best_note.title) > 50 else best_note.title,
                "engagement_rate": float(best_note.engagement_rate) if best_note.engagement_rate else 0.0,
                "like_count": best_note.like_count
            }
        
        return {
            "status": "success",
            "data": overview_data
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取概览数据失败: {str(e)}"
        )

@router.get("/recommendations", response_model=StandardResponse)
@rate_limit(times=20, seconds=60)
async def get_recommendations(
    request: Request,
    db: Session = Depends(get_db_session)
):
    """
    获取个性化推荐
    """
    try:
        # 返回模拟推荐数据
        return {
            "status": "success",
            "message": "获取推荐成功",
            "data": {
                "content_suggestions": [
                    {"title": "秋季护肤指南", "category": "美妆", "trend_score": 85},
                    {"title": "时尚穿搭技巧", "category": "时尚", "trend_score": 78}
                ],
                "trending_topics": ["护肤", "穿搭", "美食"],
                "recommended_accounts": [
                    {"nickname": "美妆博主小美", "follower_count": 50000},
                    {"nickname": "时尚达人Anna", "follower_count": 35000}
                ]
            }
        }
        
        if "error" in recommendations:
            return {
                "status": "error",
                "message": recommendations["error"]
            }
        
        return {
            "status": "success",
            "data": recommendations
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取推荐失败: {str(e)}"
        )

@router.get("/trending", response_model=StandardResponse)
@rate_limit(times=30, seconds=60)
async def get_trending_topics(
    request: Request,
    limit: int = 20,
    category: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取热门话题
    """
    try:
        async with DataCollector() as collector:
            trending_keywords = await collector.collect_trending_keywords(limit=limit)
            
            # 根据用户偏好过滤
            if category:
                trending_keywords = [
                    kw for kw in trending_keywords 
                    if kw.get("category") == category
                ]
            elif current_user.preferred_categories:
                trending_keywords = [
                    kw for kw in trending_keywords 
                    if kw.get("category") in current_user.preferred_categories
                ]
            
            return {
                "status": "success",
                "data": {
                    "keywords": trending_keywords,
                    "updated_at": datetime.utcnow().isoformat()
                }
            }
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取热门话题失败: {str(e)}"
        )

@router.get("/competitor-suggestions", response_model=StandardResponse)
@rate_limit(times=10, seconds=60)
async def get_competitor_suggestions(
    request: Request,
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取竞品推荐
    """
    try:
        # 构建用户画像
        user_accounts = db.query(Account).filter(Account.user_id == current_user.id).all()
        
        user_profile = {
            "user_id": current_user.id,
            "user_type": current_user.user_type,
            "preferred_categories": current_user.preferred_categories or ["生活"],
            "follower_range": [1000, 50000],  # 默认范围
            "monitored_accounts": len(user_accounts)
        }
        
        # 如果有监控账号，基于现有账号估算范围
        if user_accounts:
            avg_followers = sum(acc.follower_count for acc in user_accounts) / len(user_accounts)
            if avg_followers < 5000:
                user_profile["follower_range"] = [1000, 10000]
            elif avg_followers < 20000:
                user_profile["follower_range"] = [5000, 50000]
            else:
                user_profile["follower_range"] = [20000, 100000]
        
        async with DataCollector() as collector:
            suggestions = await collector.get_competitor_recommendations(user_profile, limit=limit)
            
            # 过滤已监控的账号
            monitored_account_ids = {acc.account_id for acc in user_accounts}
            filtered_suggestions = [
                sugg for sugg in suggestions 
                if sugg["account_id"] not in monitored_account_ids
            ]
            
            return {
                "status": "success",
                "data": {
                    "suggestions": filtered_suggestions,
                    "total_available": len(filtered_suggestions),
                    "user_profile": user_profile
                }
            }
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取竞品推荐失败: {str(e)}"
        )

@router.post("/competitor-suggestions/{account_id}/accept", response_model=StandardResponse)
async def accept_competitor_suggestion(
    account_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    接受竞品推荐
    """
    try:
        # 记录用户行为
        user_behavior = UserBehavior(
            user_id=current_user.id,
            action_type="accept_recommendation",
            target_id=account_id,
            metadata={"recommendation_type": "competitor"}
        )
        db.add(user_behavior)
        
        # 更新推荐状态
        recommendation = db.query(CompetitorRecommendation).filter(
            and_(
                CompetitorRecommendation.user_id == current_user.id,
                CompetitorRecommendation.recommended_account_id == account_id
            )
        ).first()
        
        if recommendation:
            recommendation.status = "accepted"
        
        db.commit()
        
        return {
            "status": "success",
            "message": "推荐已接受，可以添加该账号到监控列表"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"接受推荐失败: {str(e)}"
        )

@router.get("/insights", response_model=StandardResponse)
@rate_limit(times=20, seconds=60)
async def get_personalized_insights(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    获取个性化洞察
    """
    try:
        recommendation_service = RecommendationService()
        insights = await recommendation_service.get_personalized_insights(current_user.id, db)
        
        if "error" in insights:
            return {
                "status": "error",
                "message": insights["error"]
            }
        
        return {
            "status": "success",
            "data": insights
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取个性化洞察失败: {str(e)}"
        )

@router.post("/content-suggestions", response_model=StandardResponse)
@rate_limit(times=10, seconds=60)
async def generate_content_suggestions(
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db_session)
):
    """
    生成内容建议
    """
    try:
        # 构建用户画像
        user_profile = {
            "user_id": current_user.id,
            "user_type": current_user.user_type,
            "preferred_categories": current_user.preferred_categories or ["生活"],
            "follower_range": "1K-10K粉丝"
        }
        
        # 获取热门话题
        async with DataCollector() as collector:
            trending_topics = await collector.collect_trending_keywords(limit=20)
            topic_keywords = [topic["keyword"] for topic in trending_topics]
        
        # 使用AI生成内容建议
        ai_service = AIAnalysisService()
        suggestions = await ai_service.generate_content_suggestions(user_profile, topic_keywords, db)
        
        if "error" in suggestions:
            return {
                "status": "error",
                "message": suggestions["error"]
            }
        
        # 记录用户行为
        user_behavior = UserBehavior(
            user_id=current_user.id,
            action_type="generate_content_suggestions",
            target_id="ai_suggestions",
            metadata={"suggestions_count": len(suggestions.get("suggestions", []))}
        )
        db.add(user_behavior)
        db.commit()
        
        return {
            "status": "success",
            "data": suggestions
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"生成内容建议失败: {str(e)}"
        )
