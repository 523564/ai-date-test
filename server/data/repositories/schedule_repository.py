#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程仓储类

负责日程数据的访问逻辑，作为服务层和存储层之间的中间层。
"""

import uuid
import datetime


class ScheduleRepository:
    """日程仓储类
    
    提供日程数据的CRUD操作，依赖于ScheduleStorage实例。
    """
    
    def __init__(self, storage):
        """初始化日程仓储
        
        Args:
            storage: ScheduleStorage实例
        """
        self.storage = storage
    
    def get_user_schedules(self, user_id):
        """获取用户的所有日程
        
        Args:
            user_id: 用户ID
            
        Returns:
            list: 日程列表
        """
        return self.storage.get_user_schedules(user_id)
    
    def get_schedule_by_id(self, user_id, schedule_id):
        """根据ID获取日程
        
        Args:
            user_id: 用户ID
            schedule_id: 日程ID
            
        Returns:
            dict: 日程信息，或None如果不存在
        """
        return self.storage.get_schedule(user_id, schedule_id)
    
    def create_schedule(self, user_id, schedule_data):
        """创建新日程
        
        Args:
            user_id: 用户ID
            schedule_data: 日程数据
            
        Returns:
            dict: 创建的日程信息
        """
        return self.storage.create_schedule(user_id, schedule_data)
    
    def update_schedule(self, user_id, schedule_id, schedule_data):
        """更新日程
        
        Args:
            user_id: 用户ID
            schedule_id: 日程ID
            schedule_data: 要更新的日程数据
            
        Returns:
            dict: 更新后的日程信息，或None如果日程不存在
        """
        schedule = self.get_schedule_by_id(user_id, schedule_id)
        if not schedule:
            return None
        
        # 更新日程数据
        for key, value in schedule_data.items():
            if key in ["title", "description", "start_time", "end_time", "location"]:
                schedule[key] = value
        
        schedule["updated_at"] = datetime.datetime.now().isoformat()
        
        self.storage.save_schedule(schedule)
        return schedule
    
    def delete_schedule(self, user_id, schedule_id):
        """删除日程
        
        Args:
            user_id: 用户ID
            schedule_id: 日程ID
            
        Returns:
            bool: 删除是否成功
        """
        return self.storage.delete_schedule(user_id, schedule_id)
