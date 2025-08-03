#!/usr/bin/env python3
"""
创建所有数据库表
"""
import sys
import os
sys.path.append(os.path.dirname(__file__))

from api.database import engine, Base
from api.models import *  # 导入所有模型

def init_db():
    """初始化数据库"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")

if __name__ == "__main__":
    init_db()