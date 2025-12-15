#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
缓存管理器

统一管理不同类型的缓存实例。
"""

from .lru_cache import LRUCache

class CacheManager:
    """缓存管理器"""
    
    def __init__(self):
        """初始化缓存管理器"""
        self.caches = {}  # 存储所有缓存实例
    
    def create_cache(self, name, cache_type="lru", max_size=100):
        """创建缓存实例
        
        Args:
            name: 缓存名称
            cache_type: 缓存类型 (lru)
            max_size: 缓存最大容量
        
        Returns:
            cache: 缓存实例
        """
        if name in self.caches:
            # 如果缓存已存在，返回现有实例
            return self.caches[name]
        
        # 创建新的缓存实例
        if cache_type == "lru":
            cache = LRUCache(max_size=max_size)
        else:
            raise ValueError(f"不支持的缓存类型: {cache_type}")
        
        # 存储缓存实例
        self.caches[name] = cache
        return cache
    
    def get_cache(self, name):
        """获取缓存实例
        
        Args:
            name: 缓存名称
        
        Returns:
            cache: 缓存实例，如果不存在返回None
        """
        return self.caches.get(name)
    
    def delete_cache(self, name):
        """删除缓存实例
        
        Args:
            name: 缓存名称
        
        Returns:
            bool: 是否删除成功
        """
        if name in self.caches:
            del self.caches[name]
            return True
        return False
    
    def clear_cache(self, name):
        """清空指定缓存
        
        Args:
            name: 缓存名称
        
        Returns:
            bool: 是否清空成功
        """
        cache = self.get_cache(name)
        if cache:
            return cache.clear()
        return False
    
    def clear_all_caches(self):
        """清空所有缓存
        
        Returns:
            bool: 是否清空成功
        """
        for cache in self.caches.values():
            cache.clear()
        return True
    
    def get_cache_stats(self, name=None):
        """获取缓存统计信息
        
        Args:
            name: 缓存名称，如果为None则获取所有缓存的统计信息
        
        Returns:
            dict: 缓存统计信息
        """
        if name is not None:
            cache = self.get_cache(name)
            if cache:
                return {
                    "name": name,
                    "size": cache.size,
                    "max_size": cache.max_size,
                    "usage_ratio": cache.size / cache.max_size if cache.max_size > 0 else 0
                }
            return None
        
        # 获取所有缓存的统计信息
        stats = {}
        for name, cache in self.caches.items():
            stats[name] = {
                "size": cache.size,
                "max_size": cache.max_size,
                "usage_ratio": cache.size / cache.max_size if cache.max_size > 0 else 0
            }
        return stats

# 创建全局缓存管理器实例
global_cache_manager = CacheManager()

def get_cache(name, cache_type="lru", max_size=100):
    """获取或创建缓存实例
    
    Args:
        name: 缓存名称
        cache_type: 缓存类型 (lru)
        max_size: 缓存最大容量
    
    Returns:
        cache: 缓存实例
    """
    return global_cache_manager.create_cache(name, cache_type, max_size)