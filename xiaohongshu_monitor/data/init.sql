-- 账号表
CREATE TABLE IF NOT EXISTS accounts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    account_id VARCHAR(50) NOT NULL,
    nickname VARCHAR(100),
    avatar_url TEXT,
    follower_count INTEGER DEFAULT 0,
    following_count INTEGER DEFAULT 0,
    notes_count INTEGER DEFAULT 0,
    total_likes INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_crawl_at TIMESTAMP,
    crawl_status VARCHAR(20) DEFAULT 'pending',
    UNIQUE (user_id, account_id)
);

-- 笔记表
CREATE TABLE IF NOT EXISTS notes (
    id SERIAL PRIMARY KEY,
    note_id VARCHAR(50) NOT NULL UNIQUE,
    account_id VARCHAR(50) NOT NULL,
    title VARCHAR(200),
    content_text TEXT,
    content_type VARCHAR(20),
    publish_time TIMESTAMP,
    view_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    comment_count INTEGER DEFAULT 0,
    share_count INTEGER DEFAULT 0,
    collect_count INTEGER DEFAULT 0,
    engagement_rate DECIMAL(5,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_account_publish ON notes (account_id, publish_time);

-- 数据历史表
CREATE TABLE IF NOT EXISTS metric_history (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(20) NOT NULL,  -- 'account' or 'note'
    entity_id VARCHAR(50) NOT NULL,
    metric_name VARCHAR(30) NOT NULL,
    metric_value INTEGER,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_entity_metric ON metric_history (entity_type, entity_id, metric_name, recorded_at);

-- 关键词监控表
CREATE TABLE IF NOT EXISTS keywords (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    keyword VARCHAR(100) NOT NULL,
    heat_score INTEGER DEFAULT 0,
    trend_direction VARCHAR(10),
    related_notes_count INTEGER DEFAULT 0,
    avg_engagement DECIMAL(5,4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_crawl_at TIMESTAMP,
    UNIQUE (user_id, keyword)
);

-- 热门笔记数据
CREATE TABLE IF NOT EXISTS keyword_notes (
    id SERIAL PRIMARY KEY,
    keyword_id INTEGER NOT NULL,
    note_id VARCHAR(50) NOT NULL,
    title VARCHAR(200),
    author_nickname VARCHAR(100),
    publish_time TIMESTAMP,
    engagement_score INTEGER DEFAULT 0,
    content_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (keyword_id, note_id),
    FOREIGN KEY (keyword_id) REFERENCES keywords(id) ON DELETE CASCADE
);

-- 监控任务表
CREATE TABLE IF NOT EXISTS monitor_tasks (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    task_type VARCHAR(20) NOT NULL,  -- 'account' or 'keyword'
    target_id VARCHAR(100) NOT NULL,  -- account_id or keyword
    frequency INTEGER DEFAULT 24,  -- hours
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_run_at TIMESTAMP,
    next_run_at TIMESTAMP
);

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    plan_type VARCHAR(20) DEFAULT 'free',
    plan_expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login_at TIMESTAMP
);

-- 使用配额表
CREATE TABLE IF NOT EXISTS usage_quotas (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE,
    max_accounts INTEGER DEFAULT 2,
    max_keywords INTEGER DEFAULT 1,
    current_accounts INTEGER DEFAULT 0,
    current_keywords INTEGER DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- API请求日志表
CREATE TABLE IF NOT EXISTS api_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    endpoint VARCHAR(200) NOT NULL,
    method VARCHAR(10) NOT NULL,
    status_code INTEGER,
    response_time DECIMAL(10,3),  -- milliseconds
    ip_address VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 初始化系统管理员
INSERT INTO users (username, email, password_hash, plan_type) 
VALUES ('admin', 'admin@example.com', '$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW', 'admin')
ON CONFLICT DO NOTHING; 