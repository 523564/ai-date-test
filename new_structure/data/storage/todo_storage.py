#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项存储类

提供待办事项的持久化存储功能。
"""

import os
from .base_storage import BaseStorage
from ..models.todo_model import TodoModel

class TodoStorage(BaseStorage):
    """待办事项存储类"""
    
    def __init__(self, data_dir="data/todo", user_id=None):
        """初始化待办事项存储
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID，用于创建用户专属存储文件
        """
        if user_id:
            file_name = f"todo_{user_id}.json"
        else:
            file_name = "todo_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        super().__init__(file_path, TodoModel)
    
    def get_by_status(self, status):
        """根据状态获取待办事项"""
        return self.get_all(filter_func=lambda x: x['status'] == status)
    
    def get_by_priority(self, priority):
        """根据优先级获取待办事项"""
        return self.get_all(filter_func=lambda x: x['priority'] == priority)
    
    def get_overdue(self):
        """获取逾期的待办事项"""
        from datetime import datetime
        return self.get_all(
            filter_func=lambda x: 
                x['status'] == 'pending' and 
                x['due_date'] and 
                datetime.fromisoformat(x['due_date']) < datetime.now()
        )