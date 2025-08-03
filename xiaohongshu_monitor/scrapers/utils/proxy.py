import requests
import random
import time
import logging
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

class ProxyManager:
    """代理IP管理器"""
    
    def __init__(self, proxy_api_url: Optional[str] = None, max_retries: int = 3):
        """
        初始化代理管理器
        
        参数:
            proxy_api_url: 代理API URL (例如: "http://localhost:5010/get/")
            max_retries: 获取代理最大重试次数
        """
        self.proxy_api_url = proxy_api_url
        self.max_retries = max_retries
        self.proxy_pool = []
        self.blacklist = set()
    
    def get_proxy(self) -> Optional[str]:
        """获取一个可用代理"""
        # 如果没有配置代理API，返回None
        if not self.proxy_api_url:
            return None
        
        # 如果代理池为空，尝试获取新代理
        if not self.proxy_pool:
            self._refresh_proxy_pool()
        
        # 如果代理池仍为空，返回None
        if not self.proxy_pool:
            return None
        
        # 从代理池中随机选择一个代理
        proxy = random.choice(self.proxy_pool)
        
        return proxy
    
    def _refresh_proxy_pool(self) -> None:
        """刷新代理池"""
        for _ in range(self.max_retries):
            try:
                # 从API获取代理
                response = requests.get(self.proxy_api_url, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    proxy = data.get('proxy')
                    
                    if proxy and proxy not in self.blacklist:
                        # 添加到代理池
                        if proxy not in self.proxy_pool:
                            self.proxy_pool.append(proxy)
                        
                        # 如果代理池达到一定大小，停止获取
                        if len(self.proxy_pool) >= 5:
                            break
                    
                    # 延迟一下，防止请求过快
                    time.sleep(0.5)
                
            except Exception as e:
                logger.error(f"获取代理失败: {str(e)}")
                time.sleep(1)
    
    def mark_proxy_failed(self, proxy: str) -> None:
        """
        标记代理为失败，从代理池中移除
        
        参数:
            proxy: 失败的代理
        """
        if proxy in self.proxy_pool:
            self.proxy_pool.remove(proxy)
        
        self.blacklist.add(proxy)
        
        # 如果代理池数量较少，尝试刷新
        if len(self.proxy_pool) < 2:
            self._refresh_proxy_pool()
    
    def get_proxy_dict(self) -> Optional[Dict[str, str]]:
        """
        获取代理字典，供requests使用
        
        返回:
            代理字典 {'http': 'http://ip:port', 'https': 'http://ip:port'}
        """
        proxy = self.get_proxy()
        
        if not proxy:
            return None
        
        return {
            'http': f'http://{proxy}',
            'https': f'http://{proxy}'
        } 