#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LRU（最近最少使用）缓存实现

会淘汰最少使用的数据，是一种常用的缓存算法。
"""

from .base_cache import BaseCache
from collections import OrderedDict

class LRUCache(BaseCache):
    """LRU（最近最少使用）缓存实现"""
    
    def __init__(self, max_size=100):
        """初始化LRU缓存
        
        Args:
            max_size: 缓存最大容量
        """
        super().__init__(max_size)
        self.cache = OrderedDict()  # 使用OrderedDict实现LRU
    
    def get(self, key):
        """根据键获取缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            value: 缓存值，如果不存在返回None
        """
        if key not in self.cache:
            return None
        
        # 将访问的键移到最后，表示最近使用
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def set(self, key, value):
        """设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
        
        Returns:
            bool: 是否设置成功
        """
        if key in self.cache:
            # 如果键已存在，更新值并移到最后
            self.cache[key] = value
            self.cache.move_to_end(key)
        else:
            # 如果键不存在，检查缓存是否已满
            if self.is_full():
                # 删除最旧的键（OrderedDict的第一个元素）
                self.cache.popitem(last=False)
                self.size -= 1
            
            # 添加新键值对到最后
            self.cache[key] = value
            self.size += 1
        
        return True
    
    def delete(self, key):
        """删除缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            bool: 是否删除成功
        """
        if key in self.cache:
            del self.cache[key]
            self.size -= 1
            return True
        return False
    
    def clear(self):
        """清空缓存
        
        Returns:
            bool: 是否清空成功
        """
        self.cache.clear()
        self.size = 0
        return True
    
    def contains(self, key):
        """检查缓存中是否包含指定键
        
        Args:
            key: 缓存键
        
        Returns:
            bool: 是否包含
        """
        return key in self.cache
    
    def get_all_keys(self):
        """获取所有缓存键
        
        Returns:
            list: 缓存键列表
        """
        return list(self.cache.keys())
    
    def get_all_items(self):
        """获取所有缓存项
        
        Returns:
            list: 缓存项列表 [(key1, value1), (key2, value2), ...]
        """
        return list(self.cache.items())