#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项数据模型

定义待办事项的数据结构和操作方法。
"""

from .base_model import BaseModel
from datetime import datetime

class TodoModel(BaseModel):
    """待办事项数据模型"""
    
    def __init__(self, title, description="", status="pending", due_date=None, priority="medium", user_id=None):
        super().__init__()
        self.title = title  # 待办事项标题
        self.description = description  # 待办事项描述
        self.status = status  # 状态: pending, completed
        self.due_date = due_date  # 截止日期
        self.priority = priority  # 优先级: low, medium, high
        self.user_id = user_id  # 所属用户ID
    
    def to_dict(self):
        """将模型转换为字典格式"""
        data = super().to_dict()
        data.update({
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'due_date': self.due_date,
            'priority': self.priority,
            'user_id': self.user_id
        })
        return data
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建模型实例"""
        instance = cls(
            title=data.get('title', ''),
            description=data.get('description', ''),
            status=data.get('status', 'pending'),
            due_date=data.get('due_date'),
            priority=data.get('priority', 'medium'),
            user_id=data.get('user_id')
        )
        # 使用父类方法设置公共属性
        instance.id = data.get('id', instance.id)
        instance.created_at = data.get('created_at', instance.created_at)
        instance.updated_at = data.get('updated_at', instance.updated_at)
        return instance
    
    def complete(self):
        """标记待办事项为已完成"""
        self.status = 'completed'
        self.update()
    
    def is_overdue(self):
        """检查待办事项是否逾期"""
        if not self.due_date:
            return False
        try:
            due = datetime.fromisoformat(self.due_date)
            return datetime.now() > due and self.status == 'pending'
        except ValueError:
            return False