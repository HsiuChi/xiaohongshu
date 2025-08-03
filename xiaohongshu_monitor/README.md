# 小红书数据监控工具

一款轻量级的小红书数据监控工具，用于跟踪账号数据和热门关键词。

## 功能特点

- **账号监控**：跟踪小红书账号的粉丝数、笔记数和互动数据变化
- **关键词热度**：监控关键词热度和相关爆文
- **数据分析**：提供账号和关键词的数据分析报告
- **账号对比**：支持多账号数据对比分析

## 技术栈

- **后端**：Python + FastAPI
- **数据库**：PostgreSQL
- **缓存/队列**：Redis
- **爬虫**：Scrapy + Playwright
- **部署**：Docker + Docker Compose

## 系统架构

```
+-------------+          +-------------+          +-------------+
|    前端     |  <--->   |  FastAPI服务 |  <--->   |  PostgreSQL |
+-------------+          +-------------+          +-------------+
                              ^   ^
                              |   |
                              v   v
+-------------+          +-------------+          +-------------+
|   爬虫模块   |  <--->   |  Redis缓存   |  <--->   |  Celery任务  |
+-------------+          +-------------+          +-------------+
```

## 开发环境设置

### 前提条件

- Python 3.10+
- PostgreSQL 14+
- Redis 6+

### 安装步骤

1. 克隆代码库

```bash
git clone https://github.com/yourusername/xiaohongshu-monitor.git
cd xiaohongshu-monitor
```

2. 安装依赖

```bash
pip install -r requirements.txt
```

3. 安装Playwright浏览器

```bash
playwright install chromium
```

4. 配置环境变量

将`env.example`复制为`.env`并修改配置

```bash
cp env.example .env
```

5. 初始化数据库

```bash
# 确保PostgreSQL服务已启动
psql -U postgres -c "CREATE DATABASE xhs_monitor"
psql -U postgres -d xhs_monitor -f data/init.sql
```

## 运行应用

### 使用Docker

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

### 手动启动

1. 启动API服务

```bash
uvicorn api.main:app --reload
```

2. 启动Celery Worker

```bash
celery -A api.worker worker --loglevel=info
```

3. 启动Celery Beat

```bash
celery -A api.worker beat --loglevel=info
```

## API文档

启动服务后，可以在以下地址查看API文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 使用示例

### 添加监控账号

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/accounts",
    json={
        "account_url": "https://www.xiaohongshu.com/user/profile/5e5f5e5f5e5f5e5f5e5f5e5f",
        "nickname": "测试账号",
        "notes_limit": 30
    },
    headers={
        "Authorization": "Bearer YOUR_TOKEN_HERE"
    }
)

print(response.json())
```

### 添加监控关键词

```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/keywords",
    json={
        "keyword": "测试关键词"
    },
    headers={
        "Authorization": "Bearer YOUR_TOKEN_HERE"
    }
)

print(response.json())
```

## 项目结构

```
xiaohongshu_monitor/
├── api/                # API服务
│   ├── routers/        # API路由
│   ├── tasks/          # Celery任务
│   ├── auth.py         # 认证逻辑
│   ├── config.py       # 配置文件
│   ├── database.py     # 数据库连接
│   ├── dependencies.py # 依赖项
│   ├── main.py         # 入口文件
│   ├── models.py       # 数据模型
│   ├── schemas.py      # 数据验证模式
│   └── worker.py       # Celery工作队列配置
├── data/               # 数据文件
│   └── init.sql        # 数据库初始化脚本
├── logs/               # 日志文件
├── scrapers/           # 爬虫模块
│   ├── account_scraper/ # 账号爬虫
│   ├── keyword_scraper/ # 关键词爬虫
│   └── utils/          # 爬虫工具
├── tests/              # 测试文件
├── docker-compose.yml  # Docker Compose配置
├── env.example         # 环境变量示例
└── requirements.txt    # 依赖列表
```

## 注意事项

- 本工具仅用于学习和研究目的，请勿用于商业用途
- 请遵守小红书的robots.txt规则和使用条款
- 数据爬取频率应控制在合理范围内，避免对目标网站造成压力

## 许可证

MIT 