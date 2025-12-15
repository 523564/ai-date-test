#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项仓储类

负责待办事项数据的访问逻辑，作为服务层和存储层之间的中间层。
"""

import datetime


class TodoRepository:
    """待办事项仓储类
    
    提供待办事项数据的CRUD操作，依赖于TodoStorage实例。
    """
    
    def __init__(self, storage):
        """初始化待办事项仓储
        
        Args:
            storage: TodoStorage实例
        """
        self.storage = storage
    
    def get_user_todos(self, user_id, completed=None):
        """获取用户的待办事项
        
        Args:
            user_id: 用户ID
            completed: 可选，过滤已完成或未完成的待办事项
            
        Returns:
            list: 待办事项列表
        """
        return self.storage.get_user_todos(user_id, completed)
    
    def get_todo_by_id(self, user_id, todo_id):
        """根据ID获取待办事项
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            
        Returns:
            dict: 待办事项信息，或None如果不存在
        """
        return self.storage.get_todo(user_id, todo_id)
    
    def create_todo(self, user_id, todo_data):
        """创建新待办事项
        
        Args:
            user_id: 用户ID
            todo_data: 待办事项数据
            
        Returns:
            dict: 创建的待办事项信息
        """
        return self.storage.create_todo(user_id, todo_data)
    
    def update_todo(self, user_id, todo_id, todo_data):
        """更新待办事项
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            todo_data: 要更新的待办事项数据
            
        Returns:
            dict: 更新后的待办事项信息，或None如果待办事项不存在
        """
        todo = self.get_todo_by_id(user_id, todo_id)
        if not todo:
            return None
        
        # 更新待办事项数据
        for key, value in todo_data.items():
            if key in ["title", "description", "due_date", "priority", "completed"]:
                todo[key] = value
        
        todo["updated_at"] = datetime.datetime.now().isoformat()
        
        self.storage.save_todo(todo)
        return todo
    
    def delete_todo(self, user_id, todo_id):
        """删除待办事项
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            
        Returns:
            bool: 删除是否成功
        """
        return self.storage.delete_todo(user_id, todo_id)
    
    def update_todo_status(self, user_id, todo_id, completed):
        """更新待办事项的完成状态
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            completed: 完成状态
            
        Returns:
            dict: 更新后的待办事项信息，或None如果待办事项不存在
        """
        return self.storage.update_todo_status(user_id, todo_id, completed)
