import asyncio
import json
import hashlib
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import openai
from sqlalchemy.orm import Session
from sqlalchemy import and_

from ..config import settings
from ..models import ContentAnalysis, Note, UserBehavior, Account
from ..cache import get_async_redis_client
import logging

logger = logging.getLogger(__name__)

class AIAnalysisService:
    def __init__(self):
        self.client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None
        self.redis_client = None
        self.monthly_quota = settings.AI_ANALYSIS_MONTHLY_QUOTA
        self.cache_ttl = settings.AI_CACHE_TTL_SECONDS
        
    async def _get_redis_client(self):
        """获取Redis客户端"""
        if self.redis_client is None:
            self.redis_client = await get_async_redis_client()
        return self.redis_client
        
    def _generate_cache_key(self, content_type: str, content_id: str, analysis_type: str) -> str:
        """生成缓存键"""
        key_string = f"{content_type}:{content_id}:{analysis_type}"
        return f"ai_analysis:{hashlib.md5(key_string.encode()).hexdigest()}"
    
    async def _get_cached_analysis(self, cache_key: str) -> Optional[Dict]:
        """获取缓存的分析结果"""
        try:
            redis_client = await self._get_redis_client()
            cached_result = await redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)
        except Exception as e:
            logger.error(f"获取缓存失败: {e}")
        return None
    
    async def _cache_analysis(self, cache_key: str, result: Dict):
        """缓存分析结果"""
        try:
            redis_client = await self._get_redis_client()
            await redis_client.setex(
                cache_key, 
                self.cache_ttl, 
                json.dumps(result, ensure_ascii=False)
            )
        except Exception as e:
            logger.error(f"缓存分析结果失败: {e}")
    
    def _check_quota(self, user_id: int, db: Session) -> bool:
        """检查用户AI分析配额"""
        current_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        usage_count = db.query(ContentAnalysis).join(Note).filter(
            and_(
                ContentAnalysis.created_at >= current_month,
                Note.account_id.in_(
                    db.query(Account.account_id).filter(Account.user_id == user_id)
                )
            )
        ).count()
        
        return usage_count < self.monthly_quota
    
    async def analyze_viral_content(self, note_data: Dict, user_id: int, db: Session) -> Dict:
        """分析爆文要素"""
        if not self.client:
            return {"error": "AI服务未配置"}
        
        if not self._check_quota(user_id, db):
            return {"error": "本月AI分析次数已用完"}
        
        cache_key = self._generate_cache_key("note", note_data["note_id"], "viral")
        cached_result = await self._get_cached_analysis(cache_key)
        if cached_result:
            return cached_result
        
        try:
            prompt = f"""
            分析这条小红书笔记为什么表现出色，并给出具体的内容改进建议：

            标题：{note_data.get('title', '无标题')[:100]}
            内容：{note_data.get('content_text', '无内容')[:300]}
            数据表现：
            - 点赞数：{note_data.get('like_count', 0)}
            - 评论数：{note_data.get('comment_count', 0)}
            - 收藏数：{note_data.get('collect_count', 0)}
            - 互动率：{note_data.get('engagement_rate', 0):.2%}

            请从以下角度分析并给出建议：
            1. 标题吸引力分析
            2. 内容结构优势
            3. 情感触发点
            4. 具体改进建议（3-5条）

            请用简洁易懂的语言回答，每个建议不超过30字。
            """
            
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.7
            )
            
            analysis_text = response.choices[0].message.content
            
            # 解析AI回复，提取结构化信息
            suggestions = self._extract_suggestions(analysis_text)
            
            result = {
                "analysis_type": "viral",
                "raw_analysis": analysis_text,
                "structured_suggestions": suggestions,
                "confidence_score": 0.8,
                "created_at": datetime.utcnow().isoformat()
            }
            
            # 保存到数据库
            content_analysis = ContentAnalysis(
                note_id=note_data["note_id"],
                analysis_type="viral",
                analysis_result=result,
                confidence_score=0.8
            )
            db.add(content_analysis)
            db.commit()
            
            # 记录用户行为
            user_behavior = UserBehavior(
                user_id=user_id,
                action_type="analyze_note",
                target_id=note_data["note_id"],
                metadata={"analysis_type": "viral"}
            )
            db.add(user_behavior)
            db.commit()
            
            # 缓存结果
            await self._cache_analysis(cache_key, result)
            
            return result
            
        except Exception as e:
            logger.error(f"AI分析失败: {e}")
            return {"error": f"分析失败: {str(e)}"}
    
    def _extract_suggestions(self, analysis_text: str) -> List[Dict]:
        """从AI分析文本中提取结构化建议"""
        suggestions = []
        lines = analysis_text.split('\n')
        
        current_category = ""
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # 识别分类标题
            if any(keyword in line for keyword in ['标题', '内容', '情感', '建议']):
                current_category = line
                continue
            
            # 提取具体建议
            if line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•')):
                suggestion_text = line.split('.', 1)[-1].strip() if '.' in line else line[1:].strip()
                suggestions.append({
                    "category": current_category,
                    "suggestion": suggestion_text,
                    "priority": len(suggestions) + 1
                })
        
        return suggestions[:5]  # 最多返回5条建议
    
    async def generate_content_suggestions(self, user_profile: Dict, trending_topics: List[str], db: Session) -> Dict:
        """基于用户画像和热门话题生成内容建议"""
        if not self.client:
            return {"error": "AI服务未配置"}
        
        cache_key = self._generate_cache_key("user", str(user_profile["user_id"]), "content_suggestions")
        cached_result = await self._get_cached_analysis(cache_key)
        if cached_result:
            return cached_result
        
        try:
            prompt = f"""
            基于以下信息，为小红书创作者生成5个具体的内容创作建议：

            用户画像：
            - 用户类型：{user_profile.get('user_type', '创作者')}
            - 关注领域：{', '.join(user_profile.get('preferred_categories', ['生活']))}
            - 账号阶段：{user_profile.get('follower_range', '1K-10K粉丝')}

            当前热门话题：
            {', '.join(trending_topics[:10])}

            请生成5个具体的内容创作建议，每个建议包括：
            1. 内容主题
            2. 标题建议
            3. 内容要点（3-4个）
            4. 预期效果

            要求：
            - 贴合用户领域和当前热点
            - 标题要有吸引力
            - 内容要点要具体可执行
            - 语言简洁易懂
            """
            
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                temperature=0.8
            )
            
            suggestions_text = response.choices[0].message.content
            
            result = {
                "analysis_type": "content_suggestions",
                "suggestions": self._parse_content_suggestions(suggestions_text),
                "trending_topics_used": trending_topics[:10],
                "generated_at": datetime.utcnow().isoformat()
            }
            
            # 缓存结果（较短时间，因为热点变化快）
            redis_client = await self._get_redis_client()
            await redis_client.setex(
                cache_key, 
                3600,  # 1小时缓存
                json.dumps(result, ensure_ascii=False)
            )
            
            return result
            
        except Exception as e:
            logger.error(f"生成内容建议失败: {e}")
            return {"error": f"生成建议失败: {str(e)}"}
    
    def _parse_content_suggestions(self, suggestions_text: str) -> List[Dict]:
        """解析AI生成的内容建议"""
        suggestions = []
        current_suggestion = {}
        
        lines = suggestions_text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith(('1.', '2.', '3.', '4.', '5.')):
                if current_suggestion:
                    suggestions.append(current_suggestion)
                current_suggestion = {"theme": line.split('.', 1)[-1].strip()}
            elif '标题' in line:
                current_suggestion["title"] = line.split('：', 1)[-1].strip()
            elif '要点' in line or '内容' in line:
                current_suggestion["key_points"] = []
            elif line.startswith(('-', '•')) and "key_points" in current_suggestion:
                current_suggestion["key_points"].append(line[1:].strip())
            elif '效果' in line:
                current_suggestion["expected_result"] = line.split('：', 1)[-1].strip()
        
        if current_suggestion:
            suggestions.append(current_suggestion)
        
        return suggestions[:5]
    
    async def analyze_competitor_strategy(self, competitor_data: List[Dict], user_id: int, db: Session) -> Dict:
        """分析竞品策略"""
        if not self.client:
            return {"error": "AI服务未配置"}
        
        if not self._check_quota(user_id, db):
            return {"error": "本月AI分析次数已用完"}
        
        try:
            # 构建竞品数据摘要
            competitor_summary = []
            for comp in competitor_data[:5]:  # 最多分析5个竞品
                summary = f"""
                账号：{comp.get('nickname', '未知')}
                粉丝：{comp.get('follower_count', 0)}
                平均互动率：{comp.get('avg_engagement_rate', 0):.2%}
                发文频率：{comp.get('post_frequency', 0)}次/周
                """
                competitor_summary.append(summary)
            
            prompt = f"""
            分析以下竞品账号的运营策略，并给出具体的学习建议：

            竞品数据：
            {''.join(competitor_summary)}

            请从以下角度分析：
            1. 内容策略特点
            2. 发布时间规律
            3. 互动运营方式
            4. 可学习的优势点
            5. 具体行动建议（3-5条）

            要求简洁实用，每条建议不超过25字。
            """
            
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=400,
                temperature=0.7
            )
            
            analysis_text = response.choices[0].message.content
            
            result = {
                "analysis_type": "competitor_strategy",
                "strategy_analysis": analysis_text,
                "action_items": self._extract_action_items(analysis_text),
                "analyzed_competitors": len(competitor_data),
                "created_at": datetime.utcnow().isoformat()
            }
            
            return result
            
        except Exception as e:
            logger.error(f"竞品策略分析失败: {e}")
            return {"error": f"分析失败: {str(e)}"}
    
    def _extract_action_items(self, analysis_text: str) -> List[str]:
        """提取行动建议"""
        action_items = []
        lines = analysis_text.split('\n')
        
        in_action_section = False
        for line in lines:
            line = line.strip()
            if '建议' in line or '行动' in line:
                in_action_section = True
                continue
            
            if in_action_section and line.startswith(('1.', '2.', '3.', '4.', '5.', '-', '•')):
                action_text = line.split('.', 1)[-1].strip() if '.' in line else line[1:].strip()
                action_items.append(action_text)
        
        return action_items[:5]
