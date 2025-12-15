#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
存储工厂类

统一管理不同类型的存储实例，方便在标准存储和优化存储之间切换。
"""

from .base_storage import BaseStorage
from .optimized_storage import OptimizedStorage

class StorageFactory:
    """存储工厂类"""
    
    @staticmethod
    def create_storage(storage_type, file_path, model_class, **kwargs):
        """创建存储实例
        
        Args:
            storage_type: 存储类型 (standard/optimized)
            file_path: 存储文件路径
            model_class: 数据模型类
            **kwargs: 额外参数
        
        Returns:
            storage: 存储实例
        """
        if storage_type == 'standard':
            return BaseStorage(file_path, model_class)
        elif storage_type == 'optimized':
            batch_size = kwargs.get('batch_size', 10)
            flush_interval = kwargs.get('flush_interval', 5)
            return OptimizedStorage(file_path, model_class, batch_size, flush_interval)
        else:
            raise ValueError(f"不支持的存储类型: {storage_type}")
    
    @staticmethod
    def create_todo_storage(storage_type, data_dir="data/todo", user_id=None, **kwargs):
        """创建待办事项存储实例
        
        Args:
            storage_type: 存储类型 (standard/optimized)
            data_dir: 数据存储目录
            user_id: 用户ID
            **kwargs: 额外参数
        
        Returns:
            storage: 待办事项存储实例
        """
        from ..models.todo_model import TodoModel
        import os
        
        if user_id:
            file_name = f"todo_{user_id}.json"
        else:
            file_name = "todo_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        return StorageFactory.create_storage(storage_type, file_path, TodoModel, **kwargs)
    
    @staticmethod
    def create_schedule_storage(storage_type, data_dir="data/schedule", user_id=None, **kwargs):
        """创建日程安排存储实例
        
        Args:
            storage_type: 存储类型 (standard/optimized)
            data_dir: 数据存储目录
            user_id: 用户ID
            **kwargs: 额外参数
        
        Returns:
            storage: 日程安排存储实例
        """
        from ..models.schedule_model import ScheduleModel
        import os
        
        if user_id:
            file_name = f"schedule_{user_id}.json"
        else:
            file_name = "schedule_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        return StorageFactory.create_storage(storage_type, file_path, ScheduleModel, **kwargs)
    
    @staticmethod
    def create_conversation_storage(storage_type, data_dir="data/conversation", user_id=None, **kwargs):
        """创建对话存储实例
        
        Args:
            storage_type: 存储类型 (standard/optimized)
            data_dir: 数据存储目录
            user_id: 用户ID
            **kwargs: 额外参数
        
        Returns:
            storage: 对话存储实例
        """
        from ..models.conversation_model import ConversationModel
        import os
        
        if user_id:
            file_name = f"conversation_{user_id}.json"
        else:
            file_name = "conversation_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        return StorageFactory.create_storage(storage_type, file_path, ConversationModel, **kwargs)