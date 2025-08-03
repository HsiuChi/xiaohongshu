from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List, Dict, Any
from datetime import datetime

# 用户模型
class UserBase(BaseModel):
    username: str
    email: Optional[str] = None

class UserCreate(UserBase):
    password: str
    
    @validator('password')
    def password_must_be_strong(cls, v):
        if len(v) < 8:
            raise ValueError('密码长度必须至少为8个字符')
        return v

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    plan_type: str
    created_at: datetime
    last_login_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# 账号模型
class AccountBase(BaseModel):
    account_url: str
    nickname: Optional[str] = None

class AccountCreate(AccountBase):
    notes_limit: int = Field(default=30, ge=1, le=100)

class AccountResponse(BaseModel):
    id: int
    account_id: str
    nickname: str
    avatar_url: Optional[str] = None
    follower_count: int
    following_count: int
    notes_count: int
    total_likes: int
    created_at: datetime
    updated_at: datetime
    last_crawl_at: Optional[datetime] = None
    crawl_status: str
    
    class Config:
        orm_mode = True

# 笔记模型
class NoteBase(BaseModel):
    note_id: str
    title: Optional[str] = None

class NoteResponse(NoteBase):
    id: int
    account_id: str
    content_text: Optional[str] = None
    content_type: Optional[str] = None
    publish_time: Optional[datetime] = None
    view_count: int
    like_count: int
    comment_count: int
    share_count: int
    collect_count: int
    engagement_rate: float
    created_at: datetime
    updated_at: datetime
    
    class Config:
        orm_mode = True

# 关键词模型
class KeywordBase(BaseModel):
    keyword: str

class KeywordCreate(KeywordBase):
    pass

class KeywordResponse(KeywordBase):
    id: int
    heat_score: int
    trend_direction: Optional[str] = None
    related_notes_count: int
    avg_engagement: float
    created_at: datetime
    updated_at: datetime
    last_crawl_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

# 关键词热门笔记模型
class KeywordNoteResponse(BaseModel):
    id: int
    note_id: str
    title: Optional[str] = None
    author_nickname: Optional[str] = None
    publish_time: Optional[datetime] = None
    engagement_score: int
    content_summary: Optional[str] = None
    
    class Config:
        orm_mode = True

# 监控任务模型
class MonitorTaskBase(BaseModel):
    task_type: str
    target_id: str
    frequency: int = 24

class MonitorTaskCreate(MonitorTaskBase):
    pass

class MonitorTaskResponse(MonitorTaskBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    last_run_at: Optional[datetime] = None
    next_run_at: Optional[datetime] = None
    
    class Config:
        orm_mode = True

# 数据分析模型
class AccountAnalyticsResponse(BaseModel):
    account_id: str
    nickname: str
    stats: Dict[str, Any]
    trends: List[Dict[str, Any]]
    top_notes: List[Dict[str, Any]]

class KeywordAnalyticsResponse(BaseModel):
    keyword: str
    heat_score: int
    trend_direction: str
    stats: Dict[str, Any]
    trends: List[Dict[str, Any]]
    hot_notes: List[Dict[str, Any]]

# 用户配额模型
class UserQuotaResponse(BaseModel):
    max_accounts: int
    max_keywords: int
    current_accounts: int
    current_keywords: int
    updated_at: datetime
    
    class Config:
        orm_mode = True

# 通用响应模型
class StandardResponse(BaseModel):
    status: str
    message: Optional[str] = None
    data: Optional[Any] = None 