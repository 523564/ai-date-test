#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缓存装饰器

方便在函数上使用缓存，减少重复计算。
"""

import functools
from .cache_manager import get_cache

class cache_result:
    """缓存函数结果的装饰器"""
    
    def __init__(self, cache_name, cache_type="lru", max_size=100, ttl=None):
        """初始化缓存装饰器
        
        Args:
            cache_name: 缓存名称
            cache_type: 缓存类型 (lru)
            max_size: 缓存最大容量
            ttl: 缓存过期时间（秒），None表示永不过期
        """
        self.cache_name = cache_name
        self.cache_type = cache_type
        self.max_size = max_size
        self.ttl = ttl
        self.cache = None
    
    def __call__(self, func):
        """调用装饰器
        
        Args:
            func: 要装饰的函数
        
        Returns:
            wrapper: 装饰后的函数
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 延迟初始化缓存
            if self.cache is None:
                self.cache = get_cache(self.cache_name, self.cache_type, self.max_size)
            
            # 生成缓存键
            cache_key = self._generate_cache_key(func, args, kwargs)
            
            # 检查缓存是否存在
            cached_result = self.cache.get(cache_key)
            if cached_result is not None:
                # 检查缓存是否过期
                if self.ttl is None or not self._is_expired(cached_result):
                    return cached_result["value"]
                # 如果过期，删除缓存
                self.cache.delete(cache_key)
            
            # 执行函数并缓存结果
            result = func(*args, **kwargs)
            cache_data = {"value": result}
            if self.ttl is not None:
                import time
                cache_data["timestamp"] = time.time()
            self.cache.set(cache_key, cache_data)
            
            return result
        
        # 添加清除缓存的方法
        def clear_cache():
            if self.cache is not None:
                self.cache.clear()
        
        wrapper.clear_cache = clear_cache
        
        return wrapper
    
    def _generate_cache_key(self, func, args, kwargs):
        """生成缓存键
        
        Args:
            func: 函数
            args: 位置参数
            kwargs: 关键字参数
        
        Returns:
            str: 缓存键
        """
        # 使用函数名、参数和关键字参数生成缓存键
        key_parts = [
            func.__module__,
            func.__name__,
            str(args),
            str(sorted(kwargs.items()))
        ]
        return "_|".join(key_parts)
    
    def _is_expired(self, cached_data):
        """检查缓存是否过期
        
        Args:
            cached_data: 缓存数据
        
        Returns:
            bool: 是否过期
        """
        import time
        if "timestamp" not in cached_data:
            return False
        return time.time() - cached_data["timestamp"] > self.ttl

# 创建一个简单的缓存装饰器，使用默认缓存配置
def simple_cache(func):
    """简单的缓存装饰器，使用默认缓存配置
    
    Args:
        func: 要装饰的函数
    
    Returns:
        wrapper: 装饰后的函数
    """
    return cache_result(
        cache_name=f"{func.__module__}.{func.__name__}_cache",
        cache_type="lru",
        max_size=100
    )(func)