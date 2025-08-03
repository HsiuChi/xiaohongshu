import json
import pickle
from functools import wraps
from typing import Any, Callable, Optional, Type
import redis
from .config import settings
import asyncio
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

# 内存缓存存储
_memory_cache = {}

class CacheManager:
    """缓存管理器，支持Redis和内存缓存降级"""

    def __init__(self):
        self.redis_client = None
        self.redis_available = False
        self.memory_cache = MemoryCache()
        self._init_redis()

    def _init_redis(self):
        """初始化Redis连接"""
        try:
            if getattr(settings, 'USE_REDIS', True):
                self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
                # 测试连接
                self.redis_client.ping()
                self.redis_available = True
                logger.info("✅ Redis连接成功")
            else:
                logger.info("⚠️ Redis已禁用，使用内存缓存")
        except Exception as e:
            logger.warning(f"⚠️ Redis连接失败，使用内存缓存: {e}")
            self.redis_client = None
            self.redis_available = False

    def get_client(self):
        """获取可用的缓存客户端"""
        if self.redis_available and self.redis_client:
            return self.redis_client
        return self.memory_cache

class MemoryCache:
    """简单的内存缓存实现，兼容Redis接口"""
    def __init__(self):
        self.cache = {}

    def get(self, key: str) -> Optional[str]:
        """获取缓存值（同步版本）"""
        item = self.cache.get(key)
        if item and item['expires'] > datetime.now():
            return item['value']
        elif item:
            del self.cache[key]
        return None

    async def get_async(self, key: str) -> Optional[str]:
        """获取缓存值（异步版本）"""
        return self.get(key)

    def setex(self, key: str, seconds: int, value: str):
        """设置缓存值（同步版本）"""
        self.cache[key] = {
            'value': value,
            'expires': datetime.now() + timedelta(seconds=seconds)
        }

    async def setex_async(self, key: str, seconds: int, value: str):
        """设置缓存值（异步版本）"""
        self.setex(key, seconds, value)

    def delete(self, key: str):
        """删除缓存值"""
        self.cache.pop(key, None)

    def ping(self):
        """健康检查"""
        return True

    def scan_iter(self, match: str = "*"):
        """扫描匹配的键"""
        import fnmatch
        for key in self.cache.keys():
            if fnmatch.fnmatch(key, match):
                yield key

# 创建全局缓存管理器实例
cache_manager = CacheManager()

async def get_async_redis_client():
    """获取异步Redis客户端实例"""
    return cache_manager.get_client()

def serialize_data(data: Any) -> str:
    """序列化数据为字符串"""
    if isinstance(data, (dict, list, str, int, float, bool, type(None))):
        return json.dumps(data)
    return pickle.dumps(data).decode('latin1')

def deserialize_data(data_str: str, data_type: Optional[Type] = None) -> Any:
    """反序列化数据"""
    if data_type and not (issubclass(data_type, (dict, list, str, int, float, bool, type(None)))):
        return pickle.loads(data_str.encode('latin1'))
    
    try:
        return json.loads(data_str)
    except:
        # 如果JSON解析失败，尝试pickle
        return pickle.loads(data_str.encode('latin1'))

def cache_data(key_prefix: str, ttl: int = settings.CACHE_TTL_SECONDS):
    """
    函数装饰器，缓存函数调用结果

    参数:
        key_prefix: 缓存键前缀
        ttl: 过期时间（秒）
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            try:
                # 从参数构建缓存键
                key_parts = [key_prefix]

                # 添加所有位置参数
                key_parts.extend([str(arg) for arg in args if not str(arg).startswith('<')])

                # 添加所有关键字参数
                for k, v in kwargs.items():
                    if not str(v).startswith('<'):
                        key_parts.append(f"{k}:{v}")

                cache_key = ":".join(key_parts)
                client = cache_manager.get_client()

                # 尝试从缓存获取数据
                cached_data = client.get(cache_key)

                if cached_data:
                    return deserialize_data(cached_data)

                # 如果缓存中没有数据，调用原始函数
                result = await func(*args, **kwargs)

                # 缓存结果
                client.setex(cache_key, ttl, serialize_data(result))

                return result
            except Exception as e:
                logger.warning(f"缓存操作失败: {e}")
                # 如果缓存失败，直接调用原始函数
                return await func(*args, **kwargs)

        return wrapper

    return decorator

def invalidate_cache(key_pattern: str):
    """
    根据模式删除缓存键

    参数:
        key_pattern: 要删除的键模式 (例如: "user:*:profile")
    """
    try:
        client = cache_manager.get_client()
        for key in client.scan_iter(match=key_pattern):
            client.delete(key)
    except Exception as e:
        logger.warning(f"缓存清理失败: {e}")

def set_cache(key: str, data: Any, ttl: int = settings.CACHE_TTL_SECONDS):
    """
    手动设置缓存

    参数:
        key: 缓存键
        data: 要缓存的数据
        ttl: 过期时间（秒）
    """
    try:
        client = cache_manager.get_client()
        client.setex(key, ttl, serialize_data(data))
    except Exception as e:
        logger.warning(f"缓存设置失败: {e}")

def get_cache(key: str, data_type: Optional[Type] = None) -> Optional[Any]:
    """
    获取缓存的数据

    参数:
        key: 缓存键
        data_type: 数据类型（可选）

    返回:
        缓存的数据，如果不存在则返回None
    """
    try:
        client = cache_manager.get_client()
        data = client.get(key)
        if data:
            return deserialize_data(data, data_type)
    except Exception as e:
        logger.warning(f"缓存获取失败: {e}")
    return None

def get_redis_client():
    """获取缓存客户端实例"""
    return cache_manager.get_client()

async def get_redis_client_async():
    """获取异步缓存客户端实例"""
    return await get_async_redis_client()

def check_cache_health():
    """检查缓存系统健康状态"""
    try:
        client = cache_manager.get_client()
        client.ping()
        return True
    except Exception as e:
        logger.error(f"缓存健康检查失败: {e}")
        return False