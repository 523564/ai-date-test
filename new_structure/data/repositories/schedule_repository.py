#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程安排存储库类

提供日程安排的业务数据访问接口。
"""

from .base_repository import BaseRepository
from ..models.schedule_model import ScheduleModel
from ..storage.schedule_storage import ScheduleStorage

class ScheduleRepository(BaseRepository):
    """日程安排存储库类"""
    
    def __init__(self, data_dir="data/schedule", user_id=None):
        """初始化日程安排存储库
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID
        """
        storage = ScheduleStorage(data_dir=data_dir, user_id=user_id)
        super().__init__(storage)
    
    def create_schedule(self, title, start_time, end_time, location="", description="", attendees=None, is_recurring=False):
        """创建新的日程安排
        
        Args:
            title: 标题
            start_time: 开始时间
            end_time: 结束时间
            location: 地点
            description: 描述
            attendees: 参与者
            is_recurring: 是否重复
        
        Returns:
            ScheduleModel: 创建的日程安排
        """
        schedule = ScheduleModel(
            title=title,
            start_time=start_time,
            end_time=end_time,
            location=location,
            description=description,
            attendees=attendees,
            is_recurring=is_recurring
        )
        if self.create(schedule):
            return schedule
        return None
    
    def get_schedule_by_date(self, date):
        """获取指定日期的日程安排
        
        Args:
            date: 日期
        
        Returns:
            list: 日程安排列表
        """
        from datetime import datetime, timedelta
        start_date = datetime.combine(date, datetime.min.time()).isoformat()
        end_date = datetime.combine(date, datetime.max.time()).isoformat()
        return self.storage.get_by_date_range(start_date, end_date)
    
    def get_schedule_by_date_range(self, start_date, end_date):
        """获取日期范围内的日程安排
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            list: 日程安排列表
        """
        return self.storage.get_by_date_range(start_date, end_date)
    
    def get_upcoming_schedule(self, days=7):
        """获取未来几天的日程安排
        
        Args:
            days: 天数
        
        Returns:
            list: 日程安排列表
        """
        return self.storage.get_upcoming(days=days)
    
    def get_overlapping_schedule(self, start_time, end_time, exclude_id=None):
        """获取时间冲突的日程安排
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
            exclude_id: 排除的日程安排ID
        
        Returns:
            list: 时间冲突的日程安排列表
        """
        return self.get_all(
            filter_func=lambda x: 
                x['id'] != exclude_id and 
                ((x['start_time'] <= start_time < x['end_time']) or 
                 (x['start_time'] < end_time <= x['end_time']) or 
                 (start_time <= x['start_time'] and end_time >= x['end_time']))
        )