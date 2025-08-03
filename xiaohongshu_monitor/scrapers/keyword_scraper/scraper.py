import re
import json
import time
import logging
import random
from datetime import datetime
from typing import Dict, List, Any, Optional

from bs4 import BeautifulSoup
import requests

from scrapers.utils.base_scraper import BaseScraper

logger = logging.getLogger(__name__)

class KeywordScraper(BaseScraper):
    """小红书关键词爬虫"""
    
    def __init__(self, use_proxy: bool = False, proxy_url: Optional[str] = None):
        """
        初始化关键词爬虫
        
        参数:
            use_proxy: 是否使用代理
            proxy_url: 代理API URL
        """
        super().__init__(use_proxy, proxy_url)
    
    def search_keyword(self, keyword: str, limit: int = 30) -> Dict[str, Any]:
        """
        搜索关键词
        
        参数:
            keyword: 关键词
            limit: 结果数量限制
        
        返回:
            搜索结果数据
        """
        # 搜索URL
        url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}"
        
        try:
            # 使用Playwright获取页面内容
            content = self.get_content_with_playwright(url)
            
            if not content:
                return {
                    "keyword": keyword,
                    "notes": [],
                    "avg_likes": 0,
                    "avg_comments": 0,
                    "avg_engagement": 0,
                    "trend_factor": 1.0
                }
            
            # 解析HTML
            soup = self.parse_html(content)
            
            # 提取搜索结果
            search_data = self._extract_search_results(soup, keyword)
            
            # 限制笔记数量
            search_data["notes"] = search_data["notes"][:limit]
            
            return search_data
            
        except Exception as e:
            logger.error(f"搜索关键词失败: {keyword}, 错误: {str(e)}")
            
            return {
                "keyword": keyword,
                "notes": [],
                "avg_likes": 0,
                "avg_comments": 0,
                "avg_engagement": 0,
                "trend_factor": 1.0
            }
    
    def _extract_search_results(self, soup: BeautifulSoup, keyword: str) -> Dict[str, Any]:
        """
        从HTML中提取搜索结果
        
        参数:
            soup: BeautifulSoup对象
            keyword: 搜索关键词
        
        返回:
            搜索结果数据
        """
        notes = []
        total_likes = 0
        total_comments = 0
        trend_factor = 1.0
        
        try:
            # 提取页面中的JSON数据
            scripts = soup.find_all('script')
            data_script = None
            
            for script in scripts:
                if script.string and 'window.__INITIAL_STATE__' in script.string:
                    data_script = script.string
                    break
            
            if data_script:
                # 提取JSON数据
                json_str = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', data_script, re.DOTALL).group(1)
                data = json.loads(json_str)
                
                # 提取搜索结果列表
                search_data = data.get('search', {}).get('searchResultList', [])
                
                for note_data in search_data:
                    # 如果不是笔记，跳过
                    if note_data.get('type') != 'note':
                        continue
                    
                    note_id = note_data.get('id', '')
                    title = note_data.get('title', '')
                    content_type = note_data.get('type', '')
                    account_id = note_data.get('userId', '')
                    author_nickname = note_data.get('nickname', '')
                    
                    # 解析时间戳
                    timestamp = note_data.get('time', 0)
                    publish_time = datetime.fromtimestamp(timestamp / 1000) if timestamp else None
                    
                    # 互动数据
                    like_count = note_data.get('likes', 0)
                    comment_count = note_data.get('comments', 0)
                    collect_count = note_data.get('collects', 0)
                    share_count = note_data.get('shares', 0)
                    view_count = note_data.get('views', 0)
                    
                    # 内容
                    content_text = note_data.get('desc', '')
                    
                    # 计算互动率
                    engagement_rate = 0
                    if view_count > 0:
                        engagement_rate = (like_count + comment_count + share_count + collect_count) / view_count
                    
                    # 累加互动数据
                    total_likes += like_count
                    total_comments += comment_count
                    
                    notes.append({
                        "note_id": note_id,
                        "title": title,
                        "content_text": content_text,
                        "content_type": content_type,
                        "account_id": account_id,
                        "author_nickname": author_nickname,
                        "publish_time": publish_time,
                        "view_count": view_count,
                        "like_count": like_count,
                        "comment_count": comment_count,
                        "share_count": share_count,
                        "collect_count": collect_count,
                        "engagement_rate": engagement_rate
                    })
        
        except Exception as e:
            logger.error(f"解析搜索结果失败: {keyword}, 错误: {str(e)}")
        
        # 直接从HTML中提取搜索结果（备用方案）
        if not notes:
            try:
                note_items = soup.select('div.search-result-note-item')
                
                for item in note_items:
                    note_id = self.extract_attr(item.select_one('a'), 'href').replace('/note/', '')
                    title = self.extract_text(item.select_one('div.title'))
                    author_elem = item.select_one('div.author')
                    author_nickname = self.extract_text(author_elem) if author_elem else ""
                    
                    # 互动数据
                    like_elem = item.select_one('span.like')
                    like_count = int(self.extract_text(like_elem).replace(',', '')) if like_elem else 0
                    
                    comment_elem = item.select_one('span.comment')
                    comment_count = int(self.extract_text(comment_elem).replace(',', '')) if comment_elem else 0
                    
                    # 累加互动数据
                    total_likes += like_count
                    total_comments += comment_count
                    
                    notes.append({
                        "note_id": note_id,
                        "title": title,
                        "content_text": "",
                        "content_type": "unknown",
                        "account_id": "",
                        "author_nickname": author_nickname,
                        "publish_time": None,
                        "view_count": 0,
                        "like_count": like_count,
                        "comment_count": comment_count,
                        "share_count": 0,
                        "collect_count": 0,
                        "engagement_rate": 0
                    })
            
            except Exception as e:
                logger.error(f"备用方案解析搜索结果失败: {keyword}, 错误: {str(e)}")
        
        # 计算平均互动数据
        note_count = len(notes)
        avg_likes = total_likes / note_count if note_count > 0 else 0
        avg_comments = total_comments / note_count if note_count > 0 else 0
        
        # 计算平均互动率
        avg_engagement = 0
        engagement_count = 0
        for note in notes:
            if note["engagement_rate"] > 0:
                avg_engagement += note["engagement_rate"]
                engagement_count += 1
        
        if engagement_count > 0:
            avg_engagement = avg_engagement / engagement_count
        
        # 获取趋势因子 (根据发布时间的分布来简单估计)
        try:
            recent_notes = [note for note in notes if note["publish_time"] and 
                         (datetime.now() - note["publish_time"]).days < 7]
            trend_factor = len(recent_notes) / note_count if note_count > 0 else 1.0
            trend_factor = max(0.5, min(2.0, trend_factor * 1.5))  # 限制在0.5-2.0之间
        except Exception:
            trend_factor = 1.0
        
        return {
            "keyword": keyword,
            "notes": notes,
            "avg_likes": avg_likes,
            "avg_comments": avg_comments,
            "avg_engagement": avg_engagement,
            "trend_factor": trend_factor
        }
    
    def get_related_keywords(self, keyword: str) -> List[str]:
        """
        获取相关关键词
        
        参数:
            keyword: 关键词
        
        返回:
            相关关键词列表
        """
        # 搜索URL
        url = f"https://www.xiaohongshu.com/search_result?keyword={keyword}"
        
        try:
            # 使用Playwright获取页面内容
            content = self.get_content_with_playwright(url)
            
            if not content:
                return []
            
            # 解析HTML
            soup = self.parse_html(content)
            
            # 提取相关关键词
            related_keywords = self._extract_related_keywords(soup)
            
            return related_keywords
            
        except Exception as e:
            logger.error(f"获取相关关键词失败: {keyword}, 错误: {str(e)}")
            return []
    
    def _extract_related_keywords(self, soup: BeautifulSoup) -> List[str]:
        """
        从HTML中提取相关关键词
        
        参数:
            soup: BeautifulSoup对象
        
        返回:
            相关关键词列表
        """
        related_keywords = []
        
        try:
            # 提取页面中的JSON数据
            scripts = soup.find_all('script')
            data_script = None
            
            for script in scripts:
                if script.string and 'window.__INITIAL_STATE__' in script.string:
                    data_script = script.string
                    break
            
            if data_script:
                # 提取JSON数据
                json_str = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', data_script, re.DOTALL).group(1)
                data = json.loads(json_str)
                
                # 提取相关搜索词
                related_data = data.get('search', {}).get('relatedKeywords', [])
                
                for item in related_data:
                    keyword = item.get('keyword', '')
                    if keyword:
                        related_keywords.append(keyword)
        
        except Exception as e:
            logger.error(f"解析相关关键词失败, 错误: {str(e)}")
        
        # 直接从HTML中提取相关关键词（备用方案）
        if not related_keywords:
            try:
                keyword_items = soup.select('div.related-keywords a')
                
                for item in keyword_items:
                    keyword = self.extract_text(item)
                    if keyword:
                        related_keywords.append(keyword)
            
            except Exception as e:
                logger.error(f"备用方案解析相关关键词失败, 错误: {str(e)}")
        
        return related_keywords 