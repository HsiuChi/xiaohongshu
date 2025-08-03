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

class AccountScraper(BaseScraper):
    """小红书账号爬虫"""
    
    def __init__(self, use_proxy: bool = False, proxy_url: Optional[str] = None):
        """
        初始化账号爬虫
        
        参数:
            use_proxy: 是否使用代理
            proxy_url: 代理API URL
        """
        super().__init__(use_proxy, proxy_url)
    
    def get_account_info(self, account_id: str) -> Dict[str, Any]:
        """
        获取账号基本信息
        
        参数:
            account_id: 账号ID
        
        返回:
            账号信息字典
        """
        # 账号主页URL
        url = f"https://www.xiaohongshu.com/user/profile/{account_id}"
        
        try:
            # 使用Playwright获取页面内容
            content = self.get_content_with_playwright(url)
            
            if not content:
                return {
                    "account_id": account_id,
                    "nickname": "未知",
                    "avatar_url": "",
                    "follower_count": 0,
                    "following_count": 0,
                    "notes_count": 0,
                    "total_likes": 0
                }
            
            # 解析HTML
            soup = self.parse_html(content)
            
            # 提取账号信息
            account_info = self._extract_account_info(soup, account_id)
            
            return account_info
            
        except Exception as e:
            logger.error(f"获取账号信息失败: {account_id}, 错误: {str(e)}")
            
            return {
                "account_id": account_id,
                "nickname": "未知",
                "avatar_url": "",
                "follower_count": 0,
                "following_count": 0,
                "notes_count": 0,
                "total_likes": 0
            }
    
    def _extract_account_info(self, soup: BeautifulSoup, account_id: str) -> Dict[str, Any]:
        """
        从HTML中提取账号信息
        
        参数:
            soup: BeautifulSoup对象
            account_id: 账号ID
        
        返回:
            账号信息字典
        """
        # 尝试从页面提取数据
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
                
                # 提取用户信息
                user_data = data.get('user', {}).get('userPageData', {})
                
                nickname = user_data.get('nickname', '未知')
                avatar_url = user_data.get('images', [{}])[0].get('url', '')
                follower_count = user_data.get('follows', 0)
                following_count = user_data.get('fans', 0)
                notes_count = user_data.get('notes', 0)
                total_likes = user_data.get('liked', 0)
                
                return {
                    "account_id": account_id,
                    "nickname": nickname,
                    "avatar_url": avatar_url,
                    "follower_count": follower_count,
                    "following_count": following_count,
                    "notes_count": notes_count,
                    "total_likes": total_likes
                }
        
        except Exception as e:
            logger.error(f"解析账号信息失败: {account_id}, 错误: {str(e)}")
        
        # 直接从HTML中提取基本信息（备用方案）
        try:
            nickname_elem = soup.select_one('div.user-info h1')
            nickname = self.extract_text(nickname_elem) or "未知"
            
            avatar_elem = soup.select_one('div.user-info img')
            avatar_url = self.extract_attr(avatar_elem, 'src') or ""
            
            stats = soup.select('div.user-stats span.count')
            follower_count = int(self.extract_text(stats[0]).replace(',', '')) if len(stats) > 0 else 0
            following_count = int(self.extract_text(stats[1]).replace(',', '')) if len(stats) > 1 else 0
            notes_count = int(self.extract_text(stats[2]).replace(',', '')) if len(stats) > 2 else 0
            
            return {
                "account_id": account_id,
                "nickname": nickname,
                "avatar_url": avatar_url,
                "follower_count": follower_count,
                "following_count": following_count,
                "notes_count": notes_count,
                "total_likes": 0  # 无法直接获取
            }
            
        except Exception as e:
            logger.error(f"备用方案解析账号信息失败: {account_id}, 错误: {str(e)}")
            
            return {
                "account_id": account_id,
                "nickname": "未知",
                "avatar_url": "",
                "follower_count": 0,
                "following_count": 0,
                "notes_count": 0,
                "total_likes": 0
            }
    
    def get_notes(self, account_id: str, limit: int = 30) -> List[Dict[str, Any]]:
        """
        获取账号笔记列表
        
        参数:
            account_id: 账号ID
            limit: 最大笔记数量
        
        返回:
            笔记列表
        """
        # 笔记列表URL
        url = f"https://www.xiaohongshu.com/user/profile/{account_id}"
        
        try:
            # 使用Playwright获取页面内容
            content = self.get_content_with_playwright(url)
            
            if not content:
                return []
            
            # 解析HTML
            soup = self.parse_html(content)
            
            # 提取笔记列表
            notes = self._extract_notes(soup)
            
            # 限制数量
            return notes[:limit]
            
        except Exception as e:
            logger.error(f"获取笔记列表失败: {account_id}, 错误: {str(e)}")
            return []
    
    def _extract_notes(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """
        从HTML中提取笔记列表
        
        参数:
            soup: BeautifulSoup对象
        
        返回:
            笔记列表
        """
        notes = []
        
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
                
                # 提取笔记列表
                notes_data = data.get('user', {}).get('notes', {}).get('list', [])
                
                for note_data in notes_data:
                    note_id = note_data.get('id', '')
                    title = note_data.get('title', '')
                    content_type = note_data.get('type', '')
                    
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
                    
                    notes.append({
                        "note_id": note_id,
                        "title": title,
                        "content_text": content_text,
                        "content_type": content_type,
                        "publish_time": publish_time,
                        "view_count": view_count,
                        "like_count": like_count,
                        "comment_count": comment_count,
                        "share_count": share_count,
                        "collect_count": collect_count
                    })
        
        except Exception as e:
            logger.error(f"解析笔记列表失败, 错误: {str(e)}")
        
        # 直接从HTML中提取笔记列表（备用方案）
        if not notes:
            try:
                note_items = soup.select('div.note-item')
                
                for item in note_items:
                    note_id = self.extract_attr(item.select_one('a'), 'href').replace('/note/', '')
                    title = self.extract_text(item.select_one('div.title'))
                    
                    # 互动数据
                    like_elem = item.select_one('span.like')
                    like_count = int(self.extract_text(like_elem).replace(',', '')) if like_elem else 0
                    
                    comment_elem = item.select_one('span.comment')
                    comment_count = int(self.extract_text(comment_elem).replace(',', '')) if comment_elem else 0
                    
                    notes.append({
                        "note_id": note_id,
                        "title": title,
                        "content_text": "",
                        "content_type": "unknown",
                        "publish_time": None,
                        "view_count": 0,
                        "like_count": like_count,
                        "comment_count": comment_count,
                        "share_count": 0,
                        "collect_count": 0
                    })
            
            except Exception as e:
                logger.error(f"备用方案解析笔记列表失败, 错误: {str(e)}")
        
        return notes
    
    def get_note_detail(self, note_id: str) -> Dict[str, Any]:
        """
        获取笔记详情
        
        参数:
            note_id: 笔记ID
        
        返回:
            笔记详情字典
        """
        # 笔记详情URL
        url = f"https://www.xiaohongshu.com/explore/note/{note_id}"
        
        try:
            # 使用Playwright获取页面内容
            content = self.get_content_with_playwright(url)
            
            if not content:
                return {
                    "note_id": note_id,
                    "title": "",
                    "content_text": "",
                    "view_count": 0,
                    "like_count": 0,
                    "comment_count": 0,
                    "share_count": 0,
                    "collect_count": 0
                }
            
            # 解析HTML
            soup = self.parse_html(content)
            
            # 提取笔记详情
            note_detail = self._extract_note_detail(soup, note_id)
            
            return note_detail
            
        except Exception as e:
            logger.error(f"获取笔记详情失败: {note_id}, 错误: {str(e)}")
            
            return {
                "note_id": note_id,
                "title": "",
                "content_text": "",
                "view_count": 0,
                "like_count": 0,
                "comment_count": 0,
                "share_count": 0,
                "collect_count": 0
            }
    
    def _extract_note_detail(self, soup: BeautifulSoup, note_id: str) -> Dict[str, Any]:
        """
        从HTML中提取笔记详情
        
        参数:
            soup: BeautifulSoup对象
            note_id: 笔记ID
        
        返回:
            笔记详情字典
        """
        # 尝试从页面提取数据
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
                
                # 提取笔记详情
                note_data = data.get('note', {}).get('noteData', {})
                
                title = note_data.get('title', '')
                content_text = note_data.get('desc', '')
                
                # 互动数据
                like_count = note_data.get('likes', 0)
                comment_count = note_data.get('comments', 0)
                collect_count = note_data.get('collects', 0)
                share_count = note_data.get('shareCount', 0)
                view_count = note_data.get('views', 0)
                
                return {
                    "note_id": note_id,
                    "title": title,
                    "content_text": content_text,
                    "view_count": view_count,
                    "like_count": like_count,
                    "comment_count": comment_count,
                    "share_count": share_count,
                    "collect_count": collect_count
                }
        
        except Exception as e:
            logger.error(f"解析笔记详情失败: {note_id}, 错误: {str(e)}")
        
        # 直接从HTML中提取笔记详情（备用方案）
        try:
            title_elem = soup.select_one('h1.title')
            title = self.extract_text(title_elem) or ""
            
            content_elem = soup.select_one('div.content')
            content_text = self.extract_text(content_elem) or ""
            
            like_elem = soup.select_one('span.like-count')
            like_count = int(self.extract_text(like_elem).replace(',', '')) if like_elem else 0
            
            comment_elem = soup.select_one('span.comment-count')
            comment_count = int(self.extract_text(comment_elem).replace(',', '')) if comment_elem else 0
            
            collect_elem = soup.select_one('span.collect-count')
            collect_count = int(self.extract_text(collect_elem).replace(',', '')) if collect_elem else 0
            
            return {
                "note_id": note_id,
                "title": title,
                "content_text": content_text,
                "view_count": 0,  # 无法直接获取
                "like_count": like_count,
                "comment_count": comment_count,
                "share_count": 0,  # 无法直接获取
                "collect_count": collect_count
            }
            
        except Exception as e:
            logger.error(f"备用方案解析笔记详情失败: {note_id}, 错误: {str(e)}")
            
            return {
                "note_id": note_id,
                "title": "",
                "content_text": "",
                "view_count": 0,
                "like_count": 0,
                "comment_count": 0,
                "share_count": 0,
                "collect_count": 0
            } 