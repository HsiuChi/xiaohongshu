#!/usr/bin/env python3
"""
数据库初始化脚本
用于创建数据库表结构和初始数据
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import create_engine, text
from api.database import Base
from api.config import settings
from api.models import *  # 导入所有模型
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def ensure_data_directory():
    """确保数据目录存在"""
    data_dir = project_root / "data"
    data_dir.mkdir(exist_ok=True)
    logger.info(f"✅ 数据目录已创建: {data_dir}")

def init_database():
    """初始化数据库"""
    try:
        # 确保数据目录存在
        ensure_data_directory()
        
        # 创建数据库引擎
        logger.info(f"🔧 连接数据库: {settings.DATABASE_URL}")
        engine = create_engine(settings.DATABASE_URL, echo=True)
        
        # 删除所有表（开发环境重置）
        if settings.ENVIRONMENT == "development":
            logger.info("🗑️ 删除现有表结构...")
            Base.metadata.drop_all(bind=engine)
        
        # 创建所有表
        logger.info("📋 创建数据库表结构...")
        Base.metadata.create_all(bind=engine)
        
        # 验证表创建
        with engine.connect() as conn:
            result = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
            tables = [row[0] for row in result]
            logger.info(f"✅ 已创建表: {', '.join(tables)}")
        
        logger.info("🎉 数据库初始化完成！")
        return True
        
    except Exception as e:
        logger.error(f"❌ 数据库初始化失败: {e}")
        return False

def create_test_data():
    """创建测试数据"""
    try:
        from sqlalchemy.orm import sessionmaker
        from api.models import User, UsageQuota
        from api.auth import get_password_hash
        
        engine = create_engine(settings.DATABASE_URL)
        SessionLocal = sessionmaker(bind=engine)
        
        with SessionLocal() as db:
            # 检查是否已有测试用户
            existing_user = db.query(User).filter(User.username == "testuser").first()
            if existing_user:
                logger.info("⚠️ 测试用户已存在，跳过创建")
                return True
            
            # 创建测试用户
            test_user = User(
                username="testuser",
                email="test@example.com",
                password_hash=get_password_hash("testpass123"),
                plan_type="free",
                user_type="creator",
                onboarding_completed=True
            )
            db.add(test_user)
            db.flush()  # 获取用户ID
            
            # 创建用户配额
            user_quota = UsageQuota(
                user_id=test_user.id,
                max_accounts=2,
                max_keywords=1,
                current_accounts=0,
                current_keywords=0
            )
            db.add(user_quota)
            
            db.commit()
            logger.info("✅ 测试数据创建完成")
            logger.info("👤 测试用户: testuser / testpass123")
            
        return True
        
    except Exception as e:
        logger.error(f"❌ 测试数据创建失败: {e}")
        return False

def main():
    """主函数"""
    logger.info("🚀 开始数据库初始化...")
    
    # 初始化数据库
    if not init_database():
        sys.exit(1)
    
    # 创建测试数据
    if settings.ENVIRONMENT == "development":
        if not create_test_data():
            logger.warning("⚠️ 测试数据创建失败，但数据库初始化成功")
    
    logger.info("🎉 数据库初始化流程完成！")

if __name__ == "__main__":
    main()
