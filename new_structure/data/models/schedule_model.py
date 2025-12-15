#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程安排数据模型

定义日程安排的数据结构和操作方法。
"""

from .base_model import BaseModel
from datetime import datetime

class ScheduleModel(BaseModel):
    """日程安排数据模型"""
    
    def __init__(self, title, start_time, end_time, description="", location="", user_id=None, is_all_day=False, reminders=None):
        super().__init__()
        self.title = title  # 日程标题
        self.start_time = start_time  # 开始时间
        self.end_time = end_time  # 结束时间
        self.description = description  # 日程描述
        self.location = location  # 地点
        self.user_id = user_id  # 所属用户ID
        self.is_all_day = is_all_day  # 是否全天
        self.reminders = reminders or []  # 提醒设置
    
    def to_dict(self):
        """将模型转换为字典格式"""
        data = super().to_dict()
        data.update({
            'title': self.title,
            'start_time': self.start_time,
            'end_time': self.end_time,
            'description': self.description,
            'location': self.location,
            'user_id': self.user_id,
            'is_all_day': self.is_all_day,
            'reminders': self.reminders
        })
        return data
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建模型实例"""
        instance = cls(
            title=data.get('title', ''),
            start_time=data.get('start_time'),
            end_time=data.get('end_time'),
            description=data.get('description', ''),
            location=data.get('location', ''),
            user_id=data.get('user_id'),
            is_all_day=data.get('is_all_day', False),
            reminders=data.get('reminders', [])
        )
        # 使用父类方法设置公共属性
        instance.id = data.get('id', instance.id)
        instance.created_at = data.get('created_at', instance.created_at)
        instance.updated_at = data.get('updated_at', instance.updated_at)
        return instance
    
    def is_upcoming(self, days=7):
        """检查日程是否在未来几天内"""
        try:
            start = datetime.fromisoformat(self.start_time)
            return (start - datetime.now()).days <= days
        except ValueError:
            return False
    
    def overlaps_with(self, other_schedule):
        """检查是否与其他日程重叠"""
        try:
            self_start = datetime.fromisoformat(self.start_time)
            self_end = datetime.fromisoformat(self.end_time)
            other_start = datetime.fromisoformat(other_schedule.start_time)
            other_end = datetime.fromisoformat(other_schedule.end_time)
            return not (self_end <= other_start or self_start >= other_end)
        except ValueError:
            return False