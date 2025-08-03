from sqlalchemy import Column, Integer, String, Float, Boolean, Text, DateTime, ForeignKey, UniqueConstraint, Index, func, JSON
from sqlalchemy.orm import relationship, foreign
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=True)
    password_hash = Column(String(200), nullable=False)
    plan_type = Column(String(20), default="free")
    plan_expires_at = Column(DateTime, nullable=True)
    user_type = Column(String(20), default="creator")
    onboarding_completed = Column(Boolean, default=False)
    preferred_categories = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login_at = Column(DateTime, nullable=True)

    # 关联
    accounts = relationship("Account", back_populates="user")
    keywords = relationship("Keyword", back_populates="user")
    usage_quota = relationship("UsageQuota", back_populates="user", uselist=False)
    user_behaviors = relationship("UserBehavior", back_populates="user")

class UsageQuota(Base):
    __tablename__ = "usage_quotas"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    max_accounts = Column(Integer, default=2)
    max_keywords = Column(Integer, default=1)
    current_accounts = Column(Integer, default=0)
    current_keywords = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    user = relationship("User", back_populates="usage_quota")

class Account(Base):
    __tablename__ = "accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    account_id = Column(String(50), nullable=False)
    nickname = Column(String(100), nullable=True)
    avatar_url = Column(Text, nullable=True)
    follower_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    notes_count = Column(Integer, default=0)
    total_likes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_crawl_at = Column(DateTime, nullable=True)
    crawl_status = Column(String(20), default="pending")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'account_id', name='uq_user_account'),
    )
    
    # 关联
    user = relationship("User", back_populates="accounts")
    # notes = relationship("Note", back_populates="account")  # 暂时注释掉
    # monitor_tasks = relationship("MonitorTask", back_populates="account")  # 暂时注释掉

class Note(Base):
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(String(50), unique=True, nullable=False)
    account_id = Column(String(50), nullable=False)
    title = Column(String(200), nullable=True)
    content_text = Column(Text, nullable=True)
    content_type = Column(String(20), nullable=True)
    publish_time = Column(DateTime, nullable=True)
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    collect_count = Column(Integer, default=0)
    engagement_rate = Column(Float(precision=4), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关联
    # account = relationship("Account", back_populates="notes")  # 暂时注释掉
    keyword_notes = relationship("KeywordNote", back_populates="note")
    
    __table_args__ = (
        Index('idx_account_publish', 'account_id', 'publish_time'),
    )

class Keyword(Base):
    __tablename__ = "keywords"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    keyword = Column(String(100), nullable=False)
    heat_score = Column(Integer, default=0)
    trend_direction = Column(String(10), nullable=True)
    related_notes_count = Column(Integer, default=0)
    avg_engagement = Column(Float(precision=4), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_crawl_at = Column(DateTime, nullable=True)
    
    __table_args__ = (
        UniqueConstraint('user_id', 'keyword', name='uq_user_keyword'),
    )
    
    # 关联
    user = relationship("User", back_populates="keywords")
    keyword_notes = relationship("KeywordNote", back_populates="keyword")
    # monitor_tasks = relationship("MonitorTask", back_populates="keyword")  # 暂时注释掉

class KeywordNote(Base):
    __tablename__ = "keyword_notes"
    
    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("keywords.id", ondelete="CASCADE"), nullable=False)
    note_id = Column(String(50), ForeignKey("notes.note_id"), nullable=False)
    title = Column(String(200), nullable=True)
    author_nickname = Column(String(100), nullable=True)
    publish_time = Column(DateTime, nullable=True)
    engagement_score = Column(Integer, default=0)
    content_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint('keyword_id', 'note_id', name='uq_keyword_note'),
    )
    
    # 关联
    keyword = relationship("Keyword", back_populates="keyword_notes")
    note = relationship("Note", back_populates="keyword_notes")

class MetricHistory(Base):
    __tablename__ = "metric_history"
    
    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(20), nullable=False)  # 'account' or 'note'
    entity_id = Column(String(50), nullable=False)
    metric_name = Column(String(30), nullable=False)
    metric_value = Column(Integer, nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_entity_metric', 'entity_type', 'entity_id', 'metric_name', 'recorded_at'),
    )

class MonitorTask(Base):
    __tablename__ = "monitor_tasks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_type = Column(String(20), nullable=False)  # 'account' or 'keyword'
    target_id = Column(String(100), nullable=False)  # account_id or keyword
    frequency = Column(Integer, default=24)  # hours
    status = Column(String(20), default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_run_at = Column(DateTime, nullable=True)
    next_run_at = Column(DateTime, nullable=True)
    
    # 关联 - 暂时注释掉复杂关系
    # account = relationship("Account", back_populates="monitor_tasks")
    # keyword = relationship("Keyword", back_populates="monitor_tasks")

class APILog(Base):
    __tablename__ = "api_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True)
    endpoint = Column(String(200), nullable=False)
    method = Column(String(10), nullable=False)
    status_code = Column(Integer, nullable=True)
    response_time = Column(Float(precision=3), nullable=True)  # milliseconds
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ContentAnalysis(Base):
    __tablename__ = "content_analysis"

    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(String(50), ForeignKey("notes.note_id"), nullable=False)
    analysis_type = Column(String(20), nullable=False)  # 'viral', 'trend', 'comparison'
    analysis_result = Column(JSON, nullable=False)
    confidence_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联
    note = relationship("Note", backref="content_analyses")

class UserBehavior(Base):
    __tablename__ = "user_behaviors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action_type = Column(String(30), nullable=False)  # 'view_account', 'analyze_note', 'export_data'
    target_id = Column(String(100), nullable=True)
    action_metadata = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联
    user = relationship("User", back_populates="user_behaviors")

class CompetitorRecommendation(Base):
    __tablename__ = "competitor_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    recommended_account_id = Column(String(50), nullable=False)
    recommendation_reason = Column(String(200), nullable=True)
    similarity_score = Column(Float, default=0.0)
    status = Column(String(20), default="pending")  # 'pending', 'accepted', 'rejected'
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('user_id', 'recommended_account_id', name='uq_user_recommendation'),
    )