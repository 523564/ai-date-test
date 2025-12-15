#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础缓存接口

定义通用的缓存操作方法。
"""

class BaseCache:
    """基础缓存接口"""
    
    def __init__(self, max_size=100):
        """初始化缓存
        
        Args:
            max_size: 缓存最大容量
        """
        self.max_size = max_size
        self.size = 0
    
    def get(self, key):
        """根据键获取缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            value: 缓存值，如果不存在返回None
        """
        raise NotImplementedError
    
    def set(self, key, value):
        """设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
        
        Returns:
            bool: 是否设置成功
        """
        raise NotImplementedError
    
    def delete(self, key):
        """删除缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            bool: 是否删除成功
        """
        raise NotImplementedError
    
    def clear(self):
        """清空缓存
        
        Returns:
            bool: 是否清空成功
        """
        raise NotImplementedError
    
    def contains(self, key):
        """检查缓存中是否包含指定键
        
        Args:
            key: 缓存键
        
        Returns:
            bool: 是否包含
        """
        raise NotImplementedError
    
    def is_full(self):
        """检查缓存是否已满
        
        Returns:
            bool: 是否已满
        """
        return self.size >= self.max_size