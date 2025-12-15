#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础存储库类

所有数据存储库的基类，封装存储操作并提供更高级别的数据访问接口。
"""

class BaseRepository:
    """基础存储库类"""
    
    def __init__(self, storage):
        """初始化存储库
        
        Args:
            storage: 存储实例
        """
        self.storage = storage
    
    def create(self, item):
        """创建新项
        
        Args:
            item: 要创建的项
        
        Returns:
            bool: 是否成功创建
        """
        return self.storage.create(item)
    
    def get_all(self, filter_func=None):
        """获取所有项
        
        Args:
            filter_func: 过滤函数
        
        Returns:
            list: 项列表
        """
        return self.storage.get_all(filter_func=filter_func)
    
    def get_by_id(self, item_id):
        """根据ID获取项
        
        Args:
            item_id: 项ID
        
        Returns:
            item: 项实例
        """
        return self.storage.get_by_id(item_id)
    
    def update(self, item_id, **kwargs):
        """更新项
        
        Args:
            item_id: 项ID
            kwargs: 要更新的属性
        
        Returns:
            bool: 是否成功更新
        """
        return self.storage.update(item_id, **kwargs)
    
    def delete(self, item_id):
        """删除项
        
        Args:
            item_id: 项ID
        
        Returns:
            bool: 是否成功删除
        """
        return self.storage.delete(item_id)
    
    def count(self, filter_func=None):
        """获取项的数量
        
        Args:
            filter_func: 过滤函数
        
        Returns:
            int: 项数量
        """
        return self.storage.count(filter_func=filter_func)