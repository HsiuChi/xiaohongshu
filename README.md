# 小红书运营数据监控产品

一个基于AI驱动的小红书运营数据监控和分析平台，帮助个人创作者通过数据洞察提升内容表现。

## ✨ 核心功能

### 🎯 智能竞品监控
- **一键添加监控**: 输入小红书账号链接即可开始监控
- **实时数据更新**: 自动采集粉丝数、互动率等关键指标
- **智能推荐**: AI推荐相似度高的竞品账号

### 🤖 AI驱动分析
- **爆文要素分析**: 深度解析高互动内容的成功要素
- **内容改进建议**: 基于数据提供具体的优化建议
- **个性化内容建议**: 结合热门话题生成创作灵感

### 📊 数据可视化
- **直观仪表盘**: 核心指标一目了然
- **趋势分析**: 粉丝增长和互动率变化趋势
- **对比分析**: 与竞品的数据对比

### 🔥 热门话题监测
- **实时热点**: 追踪最新热门话题和关键词
- **机会发现**: 识别内容创作机会
- **创作角度建议**: AI推荐内容创作角度

## 🚀 快速开始

### 系统要求
- Node.js 16+
- Python 3.8+
- PostgreSQL 12+
- Redis 6+

### 一键启动

**Linux/macOS:**
```bash
chmod +x start.sh
./start.sh
```

**Windows:**
```cmd
start.bat
```

### 手动安装

1. **克隆项目**
```bash
git clone <repository-url>
cd xiaohongshu
```

2. **配置环境**
```bash
cp xiaohongshu_monitor/.env.example xiaohongshu_monitor/.env
# 编辑 .env 文件，配置数据库连接和API密钥
```

3. **安装后端依赖**
```bash
cd xiaohongshu_monitor
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

4. **安装前端依赖**
```bash
cd ..
npm install
```

5. **初始化数据库**
```bash
cd xiaohongshu_monitor
alembic upgrade head
```

6. **启动服务**
```bash
# 启动后端 (终端1)
cd xiaohongshu_monitor
source venv/bin/activate
uvicorn api.main:app --reload

# 启动前端 (终端2)
cd ..
npm run dev
```

## 🔧 配置说明

### 环境变量配置

编辑 `xiaohongshu_monitor/.env` 文件：

```env
# 数据库配置
DATABASE_URL=postgresql://username:password@localhost:5432/xhs_monitor

# Redis配置
REDIS_URL=redis://localhost:6379/0

# AI功能配置 (可选，启用AI分析功能)
OPENAI_API_KEY=your_openai_api_key_here

# JWT密钥 (生产环境请修改)
JWT_SECRET_KEY=your_secret_key_here
```

### 数据库设置

1. **创建数据库**
```sql
CREATE DATABASE xhs_monitor;
```

2. **运行迁移**
```bash
cd xiaohongshu_monitor
alembic upgrade head
```

## 📱 使用指南

### 1. 注册登录
- 访问 http://localhost:3000
- 注册新账号或使用现有账号登录

### 2. 添加监控账号
- 进入"账号管理"页面
- 点击"添加账号"
- 输入小红书账号链接
- 系统自动开始数据采集

### 3. 查看数据分析
- 在仪表盘查看整体数据概览
- 点击具体账号查看详细数据
- 使用AI分析功能深度解析爆文

### 4. 获取内容建议
- 在仪表盘点击"AI内容建议"
- 系统基于热门话题生成个性化建议
- 复制建议内容用于创作参考

## 🏗️ 技术架构

### 后端技术栈
- **FastAPI**: 高性能Python Web框架
- **SQLAlchemy**: ORM数据库操作
- **PostgreSQL**: 主数据库
- **Redis**: 缓存和会话管理
- **Celery**: 异步任务处理
- **OpenAI API**: AI分析功能

### 前端技术栈
- **React 18**: 用户界面框架
- **TypeScript**: 类型安全的JavaScript
- **Vite**: 快速构建工具
- **Ant Design**: UI组件库
- **Redux Toolkit**: 状态管理

### 数据采集策略
- **智能爬虫**: 自研爬虫系统，支持代理轮换
- **API集成**: 集成第三方数据API
- **缓存优化**: 多层缓存提升响应速度
- **限流保护**: 避免被反爬虫机制检测

## 🔒 安全特性

- **JWT认证**: 安全的用户身份验证
- **API限流**: 防止恶意请求
- **数据加密**: 敏感数据加密存储
- **CORS配置**: 跨域请求安全控制

## 📊 功能特色

### AI驱动的内容分析
- 使用GPT-3.5-turbo分析爆文要素
- 提供具体可执行的改进建议
- 成本控制：月预算1000元内

### 智能推荐系统
- 基于用户画像推荐竞品账号
- 个性化内容创作建议
- 热门话题机会发现

### 数据可视化
- 实时数据更新
- 交互式图表展示
- 多维度数据对比

## 🧪 测试

### 运行单元测试
```bash
# 后端测试
cd xiaohongshu_monitor
pytest tests/

# 前端测试
npm test
```

### 端到端测试
```bash
npm run test:e2e
```

## 📈 性能优化

- **数据库索引**: 优化查询性能
- **Redis缓存**: 减少数据库访问
- **CDN加速**: 静态资源加速
- **代码分割**: 前端按需加载

## 🔄 部署指南

### Docker部署
```bash
docker-compose up -d
```

### 生产环境配置
1. 修改环境变量配置
2. 配置HTTPS证书
3. 设置反向代理
4. 配置监控和日志

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🆘 常见问题

### Q: AI分析功能无法使用？
A: 请确保在 `.env` 文件中配置了有效的 `OPENAI_API_KEY`

### Q: 数据采集失败？
A: 检查网络连接和代理配置，确保能够访问小红书

### Q: 前端页面无法加载？
A: 确保后端服务正常运行，检查API接口连通性

### Q: 数据库连接失败？
A: 检查PostgreSQL服务状态和连接配置

## 📞 技术支持

如有问题，请通过以下方式联系：
- 提交 GitHub Issue
- 发送邮件至技术支持

---

**让数据驱动内容创作，让AI助力运营增长！** 🚀
