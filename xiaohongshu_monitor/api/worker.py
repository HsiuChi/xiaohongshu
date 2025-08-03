from celery import Celery
from datetime import datetime, timedelta
from .config import settings

# 创建Celery实例
celery_app = Celery(
    "xhs_monitor",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# 配置Celery
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=False,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    broker_connection_retry_on_startup=True
)

# 配置任务路由
celery_app.conf.task_routes = {
    "api.tasks.account.*": {"queue": "account_tasks"},
    "api.tasks.keyword.*": {"queue": "keyword_tasks"},
    "api.tasks.analytics.*": {"queue": "analytics_tasks"},
}

# 配置定时任务
celery_app.conf.beat_schedule = {
    "update_account_base_info": {
        "task": "api.tasks.account.update_all_accounts_base_info",
        "schedule": timedelta(hours=12),
        "options": {"queue": "account_tasks"}
    },
    "update_notes_data": {
        "task": "api.tasks.account.update_all_notes_data",
        "schedule": timedelta(hours=24),
        "options": {"queue": "account_tasks"}
    },
    "update_keywords_heat": {
        "task": "api.tasks.keyword.update_all_keywords_heat",
        "schedule": timedelta(hours=6),
        "options": {"queue": "keyword_tasks"}
    },
    "generate_daily_reports": {
        "task": "api.tasks.analytics.generate_daily_reports",
        "schedule": timedelta(days=1),
        "options": {"queue": "analytics_tasks"}
    },
    "clean_expired_data": {
        "task": "api.tasks.analytics.clean_expired_data",
        "schedule": timedelta(days=7),
        "options": {"queue": "analytics_tasks"}
    },
}

# 导入任务模块（这样Celery可以发现所有任务）
celery_app.autodiscover_tasks(["api.tasks.account", "api.tasks.keyword", "api.tasks.analytics"]) 