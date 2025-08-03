import time
import logging
import random
from typing import Optional, Dict, Any, List

import requests
from playwright.sync_api import sync_playwright, Page, Browser
from bs4 import BeautifulSoup

from .proxy import ProxyManager
from .headers import get_headers, get_api_headers

logger = logging.getLogger(__name__)

class BaseScraper:
    """爬虫基类"""
    
    def __init__(self, use_proxy: bool = False, proxy_url: Optional[str] = None):
        """
        初始化爬虫
        
        参数:
            use_proxy: 是否使用代理
            proxy_url: 代理API URL
        """
        self.use_proxy = use_proxy
        self.proxy_manager = ProxyManager(proxy_url) if use_proxy else None
        self._browser = None
        self._page = None
    
    def _get_random_delay(self) -> float:
        """获取随机延迟时间"""
        return random.uniform(1.0, 3.0)
    
    def _requests_get(self, url: str, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        """
        使用requests发送GET请求
        
        参数:
            url: 请求URL
            params: 请求参数
        
        返回:
            Response对象
        """
        headers = get_headers()
        proxies = self.proxy_manager.get_proxy_dict() if self.use_proxy else None
        
        response = requests.get(
            url=url,
            headers=headers,
            params=params,
            proxies=proxies,
            timeout=10
        )
        
        # 随机延迟
        time.sleep(self._get_random_delay())
        
        return response
    
    def _requests_post(self, url: str, json: Optional[Dict[str, Any]] = None, data: Optional[Dict[str, Any]] = None) -> requests.Response:
        """
        使用requests发送POST请求
        
        参数:
            url: 请求URL
            json: JSON数据
            data: 表单数据
        
        返回:
            Response对象
        """
        headers = get_api_headers()
        proxies = self.proxy_manager.get_proxy_dict() if self.use_proxy else None
        
        response = requests.post(
            url=url,
            headers=headers,
            json=json,
            data=data,
            proxies=proxies,
            timeout=10
        )
        
        # 随机延迟
        time.sleep(self._get_random_delay())
        
        return response
    
    def _init_playwright(self) -> None:
        """初始化Playwright"""
        if not self._browser:
            playwright = sync_playwright().start()
            
            # 浏览器配置
            browser_args = [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--no-first-run',
                '--disable-notifications',
                '--disable-extensions',
                '--disable-infobars',
                '--window-size=1920,1080',
            ]
            
            # 启动浏览器
            self._browser = playwright.chromium.launch(
                headless=True,
                args=browser_args
            )
            
            # 创建新页面
            self._page = self._browser.new_page()
            
            # 设置超时时间
            self._page.set_default_timeout(30000)
            
            # 设置UA
            self._page.set_extra_http_headers({
                'User-Agent': get_headers()['User-Agent']
            })
    
    def _close_playwright(self) -> None:
        """关闭Playwright"""
        if self._page:
            self._page.close()
            self._page = None
        
        if self._browser:
            self._browser.close()
            self._browser = None
    
    def get_content_with_playwright(self, url: str) -> str:
        """
        使用Playwright获取网页内容
        
        参数:
            url: 网页URL
        
        返回:
            网页内容
        """
        try:
            self._init_playwright()
            
            # 访问URL
            self._page.goto(url)
            
            # 等待页面加载完成
            self._page.wait_for_load_state('networkidle')
            
            # 随机延迟
            time.sleep(self._get_random_delay())
            
            # 获取页面内容
            content = self._page.content()
            
            return content
            
        except Exception as e:
            logger.error(f"Playwright获取页面失败: {url}, 错误: {str(e)}")
            return ""
        
        finally:
            # 关闭浏览器
            self._close_playwright()
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """
        解析HTML
        
        参数:
            html: HTML内容
        
        返回:
            BeautifulSoup对象
        """
        return BeautifulSoup(html, 'html.parser')
    
    def extract_text(self, element) -> str:
        """
        提取元素文本
        
        参数:
            element: BeautifulSoup元素
        
        返回:
            文本内容
        """
        if not element:
            return ""
        
        return element.get_text(strip=True)
    
    def extract_attr(self, element, attr: str) -> str:
        """
        提取元素属性
        
        参数:
            element: BeautifulSoup元素
            attr: 属性名
        
        返回:
            属性值
        """
        if not element:
            return ""
        
        return element.get(attr, "")
    
    def cleanup(self) -> None:
        """清理资源"""
        self._close_playwright() 