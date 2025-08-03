import asyncio
import aiohttp
import random
import time
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import logging

from ..config import settings
from ..cache import get_redis_client

logger = logging.getLogger(__name__)

class ProxyManager:
    def __init__(self):
        self.redis_client = get_redis_client()
        self.proxy_pool = []
        self.failed_proxies = set()
        self.last_rotation = datetime.now()
        self.rotation_interval = settings.PROXY_ROTATION_INTERVAL
        
    async def initialize_proxy_pool(self):
        """初始化代理池"""
        try:
            # 从Redis获取已有代理
            cached_proxies = await self.redis_client.get("proxy_pool")
            if cached_proxies:
                import json
                self.proxy_pool = json.loads(cached_proxies)
                logger.info(f"从缓存加载了 {len(self.proxy_pool)} 个代理")
                return
            
            # 如果没有缓存，生成模拟代理池
            await self._generate_mock_proxy_pool()
            
        except Exception as e:
            logger.error(f"初始化代理池失败: {e}")
            await self._generate_mock_proxy_pool()
    
    async def _generate_mock_proxy_pool(self):
        """生成模拟代理池（用于开发测试）"""
        mock_proxies = []
        
        # 生成模拟代理IP
        for i in range(settings.PROXY_POOL_SIZE):
            proxy = {
                "ip": f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
                "port": random.randint(8000, 9999),
                "username": f"user_{i}",
                "password": f"pass_{i}",
                "protocol": "http",
                "country": random.choice(["CN", "US", "SG", "JP"]),
                "speed": random.uniform(0.5, 3.0),  # 响应时间（秒）
                "success_rate": random.uniform(0.7, 0.95),
                "last_used": None,
                "fail_count": 0,
                "created_at": datetime.now().isoformat()
            }
            mock_proxies.append(proxy)
        
        self.proxy_pool = mock_proxies
        
        # 缓存到Redis
        try:
            import json
            await self.redis_client.setex(
                "proxy_pool", 
                3600,  # 1小时
                json.dumps(mock_proxies, default=str)
            )
        except Exception as e:
            logger.error(f"缓存代理池失败: {e}")
        
        logger.info(f"生成了 {len(mock_proxies)} 个模拟代理")
    
    async def get_proxy(self) -> Optional[Dict]:
        """获取可用代理"""
        if not self.proxy_pool:
            await self.initialize_proxy_pool()
        
        # 检查是否需要轮换代理池
        if self._should_rotate_pool():
            await self._rotate_proxy_pool()
        
        # 过滤可用代理
        available_proxies = [
            proxy for proxy in self.proxy_pool 
            if self._is_proxy_available(proxy)
        ]
        
        if not available_proxies:
            logger.warning("没有可用代理，尝试重新初始化代理池")
            await self.initialize_proxy_pool()
            available_proxies = self.proxy_pool[:10]  # 取前10个
        
        if available_proxies:
            # 选择最优代理（基于成功率和速度）
            proxy = self._select_best_proxy(available_proxies)
            proxy["last_used"] = datetime.now().isoformat()
            return proxy
        
        return None
    
    def _should_rotate_pool(self) -> bool:
        """检查是否需要轮换代理池"""
        time_since_rotation = (datetime.now() - self.last_rotation).total_seconds()
        return time_since_rotation > self.rotation_interval
    
    async def _rotate_proxy_pool(self):
        """轮换代理池"""
        try:
            # 重置失败计数
            for proxy in self.proxy_pool:
                proxy["fail_count"] = max(0, proxy["fail_count"] - 1)
            
            # 移除失败次数过多的代理
            self.proxy_pool = [
                proxy for proxy in self.proxy_pool 
                if proxy["fail_count"] < 5
            ]
            
            # 如果代理池太小，补充新代理
            if len(self.proxy_pool) < settings.PROXY_POOL_SIZE // 2:
                await self._add_new_proxies()
            
            self.last_rotation = datetime.now()
            logger.info(f"代理池轮换完成，当前可用代理: {len(self.proxy_pool)}")
            
        except Exception as e:
            logger.error(f"轮换代理池失败: {e}")
    
    async def _add_new_proxies(self):
        """添加新代理"""
        new_proxy_count = settings.PROXY_POOL_SIZE - len(self.proxy_pool)
        
        for i in range(new_proxy_count):
            proxy = {
                "ip": f"10.0.{random.randint(1, 255)}.{random.randint(1, 255)}",
                "port": random.randint(8000, 9999),
                "username": f"newuser_{i}",
                "password": f"newpass_{i}",
                "protocol": "http",
                "country": random.choice(["CN", "US", "SG", "JP"]),
                "speed": random.uniform(0.5, 3.0),
                "success_rate": random.uniform(0.8, 0.95),
                "last_used": None,
                "fail_count": 0,
                "created_at": datetime.now().isoformat()
            }
            self.proxy_pool.append(proxy)
    
    def _is_proxy_available(self, proxy: Dict) -> bool:
        """检查代理是否可用"""
        # 检查失败次数
        if proxy["fail_count"] >= 3:
            return False
        
        # 检查最近使用时间（避免频繁使用同一代理）
        if proxy["last_used"]:
            try:
                last_used = datetime.fromisoformat(proxy["last_used"])
                if (datetime.now() - last_used).total_seconds() < 60:  # 1分钟内不重复使用
                    return False
            except:
                pass
        
        # 检查成功率
        if proxy["success_rate"] < 0.5:
            return False
        
        return True
    
    def _select_best_proxy(self, available_proxies: List[Dict]) -> Dict:
        """选择最优代理"""
        # 计算代理评分（成功率 * 0.7 + 速度评分 * 0.3）
        for proxy in available_proxies:
            speed_score = max(0, 1 - proxy["speed"] / 5.0)  # 速度越快分数越高
            proxy["score"] = proxy["success_rate"] * 0.7 + speed_score * 0.3
        
        # 按评分排序，选择最优的
        available_proxies.sort(key=lambda x: x["score"], reverse=True)
        return available_proxies[0]
    
    async def mark_proxy_success(self, proxy: Dict):
        """标记代理使用成功"""
        try:
            # 提高成功率
            proxy["success_rate"] = min(1.0, proxy["success_rate"] + 0.01)
            proxy["fail_count"] = max(0, proxy["fail_count"] - 1)
            
            # 更新缓存
            await self._update_proxy_cache()
            
        except Exception as e:
            logger.error(f"标记代理成功失败: {e}")
    
    async def mark_proxy_failure(self, proxy: Dict):
        """标记代理使用失败"""
        try:
            # 降低成功率
            proxy["success_rate"] = max(0.0, proxy["success_rate"] - 0.05)
            proxy["fail_count"] += 1
            
            # 如果失败次数过多，从池中移除
            if proxy["fail_count"] >= 5:
                self.proxy_pool = [p for p in self.proxy_pool if p != proxy]
                logger.info(f"移除失败代理: {proxy['ip']}:{proxy['port']}")
            
            # 更新缓存
            await self._update_proxy_cache()
            
        except Exception as e:
            logger.error(f"标记代理失败失败: {e}")
    
    async def _update_proxy_cache(self):
        """更新代理池缓存"""
        try:
            import json
            await self.redis_client.setex(
                "proxy_pool", 
                3600,
                json.dumps(self.proxy_pool, default=str)
            )
        except Exception as e:
            logger.error(f"更新代理缓存失败: {e}")
    
    async def test_proxy(self, proxy: Dict) -> bool:
        """测试代理可用性"""
        try:
            proxy_url = f"http://{proxy['username']}:{proxy['password']}@{proxy['ip']}:{proxy['port']}"
            
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.get(
                    "http://httpbin.org/ip",
                    proxy=proxy_url
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.debug(f"代理测试成功: {proxy['ip']} -> {data.get('origin')}")
                        return True
                    else:
                        logger.warning(f"代理测试失败: {proxy['ip']} 状态码: {response.status}")
                        return False
                        
        except Exception as e:
            logger.warning(f"代理测试异常: {proxy['ip']} 错误: {e}")
            return False
    
    async def get_proxy_stats(self) -> Dict:
        """获取代理池统计信息"""
        if not self.proxy_pool:
            return {
                "total_proxies": 0,
                "available_proxies": 0,
                "average_success_rate": 0.0,
                "average_speed": 0.0
            }
        
        available_count = len([p for p in self.proxy_pool if self._is_proxy_available(p)])
        avg_success_rate = sum(p["success_rate"] for p in self.proxy_pool) / len(self.proxy_pool)
        avg_speed = sum(p["speed"] for p in self.proxy_pool) / len(self.proxy_pool)
        
        return {
            "total_proxies": len(self.proxy_pool),
            "available_proxies": available_count,
            "average_success_rate": round(avg_success_rate, 3),
            "average_speed": round(avg_speed, 2),
            "last_rotation": self.last_rotation.isoformat()
        }
    
    async def refresh_proxy_pool(self):
        """刷新整个代理池"""
        try:
            logger.info("开始刷新代理池...")
            
            # 清空当前代理池
            self.proxy_pool = []
            self.failed_proxies = set()
            
            # 重新初始化
            await self.initialize_proxy_pool()
            
            logger.info(f"代理池刷新完成，新代理数量: {len(self.proxy_pool)}")
            
        except Exception as e:
            logger.error(f"刷新代理池失败: {e}")
    
    def get_proxy_for_url(self, url: str) -> Optional[str]:
        """为特定URL获取代理字符串"""
        proxy = asyncio.create_task(self.get_proxy())
        
        try:
            proxy_data = asyncio.get_event_loop().run_until_complete(proxy)
            if proxy_data:
                return f"http://{proxy_data['username']}:{proxy_data['password']}@{proxy_data['ip']}:{proxy_data['port']}"
        except Exception as e:
            logger.error(f"获取代理字符串失败: {e}")
        
        return None
