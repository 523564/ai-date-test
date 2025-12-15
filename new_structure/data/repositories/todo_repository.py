#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项存储库类

提供待办事项的业务数据访问接口。
"""

from .base_repository import BaseRepository
from ..models.todo_model import TodoModel
from ..storage.todo_storage import TodoStorage

class TodoRepository(BaseRepository):
    """待办事项存储库类"""
    
    def __init__(self, data_dir="data/todo", user_id=None):
        """初始化待办事项存储库
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID
        """
        storage = TodoStorage(data_dir=data_dir, user_id=user_id)
        super().__init__(storage)
    
    def create_todo(self, title, description="", priority="medium", due_date=None, tags=None):
        """创建新的待办事项
        
        Args:
            title: 标题
            description: 描述
            priority: 优先级 (high/medium/low)
            due_date: 截止日期
            tags: 标签列表
        
        Returns:
            TodoModel: 创建的待办事项
        """
        todo = TodoModel(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            tags=tags
        )
        if self.create(todo):
            return todo
        return None
    
    def get_pending_todos(self):
        """获取所有待处理的待办事项"""
        return self.storage.get_by_status('pending')
    
    def get_completed_todos(self):
        """获取所有已完成的待办事项"""
        return self.storage.get_by_status('completed')
    
    def get_high_priority_todos(self):
        """获取所有高优先级的待办事项"""
        return self.storage.get_by_priority('high')
    
    def get_overdue_todos(self):
        """获取所有逾期的待办事项"""
        return self.storage.get_overdue()
    
    def mark_as_completed(self, todo_id):
        """将待办事项标记为已完成
        
        Args:
            todo_id: 待办事项ID
        
        Returns:
            bool: 是否成功标记
        """
        return self.update(todo_id, status='completed')
    
    def mark_as_pending(self, todo_id):
        """将待办事项标记为待处理
        
        Args:
            todo_id: 待办事项ID
        
        Returns:
            bool: 是否成功标记
        """
        return self.update(todo_id, status='pending')
    
    def get_todos_by_tags(self, tags):
        """根据标签获取待办事项
        
        Args:
            tags: 标签列表
        
        Returns:
            list: 待办事项列表
        """
        return self.get_all(
            filter_func=lambda x: set(tags).issubset(set(x['tags']))
        )