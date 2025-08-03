from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings
from contextlib import contextmanager
import os
import logging

logger = logging.getLogger(__name__)

# 确保数据目录存在
def ensure_data_directory():
    data_dir = os.path.dirname(settings.DATABASE_URL.replace('sqlite:///', ''))
    if data_dir and not os.path.exists(data_dir):
        os.makedirs(data_dir, exist_ok=True)
        logger.info(f"Created data directory: {data_dir}")

# 创建数据目录
ensure_data_directory()

# 创建SQLAlchemy引擎
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,  # 连接池预检查
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础Model类
Base = declarative_base()

# 数据库会话上下文管理器
@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 获取数据库会话
def get_db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 数据库健康检查
def check_database_health():
    """检查数据库连接是否正常"""
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        return True
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return False

# 初始化数据库表
def init_database_tables():
    """初始化数据库表结构"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully")
        return True
    except Exception as e:
        logger.error(f"Failed to initialize database tables: {e}")
        return False