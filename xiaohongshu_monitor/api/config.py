import os
from pydantic import BaseSettings
from typing import Optional
from functools import lru_cache

class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "小红书数据监控服务"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    ENVIRONMENT: str = "development"

    # 数据库配置
    DATABASE_URL: str = "sqlite:///./data/xhs_monitor.db"

    # Redis配置
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT认证
    JWT_SECRET_KEY: str = "your_secret_key_here"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # 爬虫配置
    SCRAPER_REQUEST_DELAY: float = 2.0
    SCRAPER_CONCURRENT_REQUESTS: int = 8
    PROXY_POOL_URL: Optional[str] = None
    USE_PROXY: bool = False

    # 限流配置
    RATE_LIMIT_PER_MINUTE: int = 60

    # 缓存配置
    CACHE_TTL_SECONDS: int = 1800

    # AI分析配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    AI_ANALYSIS_MONTHLY_QUOTA: int = 1000
    AI_CACHE_TTL_SECONDS: int = 86400

    # 数据源配置
    WEIBO_API_KEY: Optional[str] = None
    BAIDU_INDEX_API_KEY: Optional[str] = None
    DOUYIN_API_KEY: Optional[str] = None

    # 代理配置
    PROXY_POOL_SIZE: int = 50
    PROXY_ROTATION_INTERVAL: int = 300

    class Config:
        env_file = ".env"
        env_file_encoding = 'utf-8'
        case_sensitive = True

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings() 