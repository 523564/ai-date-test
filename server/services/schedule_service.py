#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程服务类

负责处理日程的业务逻辑，包括日程的创建、查询、更新和删除操作。
"""


class ScheduleService:
    """日程服务类
    
    处理日程相关的业务逻辑，依赖于ScheduleRepository实例。
    """
    
    def __init__(self, schedule_repo):
        """初始化日程服务
        
        Args:
            schedule_repo: ScheduleRepository实例
        """
        self.schedule_repo = schedule_repo
    
    def create_schedule(self, schedule_data, user_id):
        """创建新日程
        
        Args:
            schedule_data: 日程数据
            user_id: 用户ID
            
        Returns:
            dict: 创建的日程信息
        """
        if not schedule_data.get("title"):
            raise ValueError("日程标题是必填项")
        
        return self.schedule_repo.create_schedule(user_id, schedule_data)
    
    def get_schedule(self, schedule_id, user_id):
        """获取日程详情
        
        Args:
            schedule_id: 日程ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 日程信息，或None如果不存在或无权限访问
        """
        schedule = self.schedule_repo.get_schedule_by_id(user_id, schedule_id)
        if not schedule or schedule["user_id"] != user_id:
            return None
        return schedule
    
    def get_user_schedules(self, user_id):
        """获取用户的所有日程
        
        Args:
            user_id: 用户ID
            
        Returns:
            list: 用户的日程列表
        """
        return self.schedule_repo.get_user_schedules(user_id)
    
    def update_schedule(self, schedule_id, schedule_data, user_id):
        """更新日程
        
        Args:
            schedule_id: 日程ID
            schedule_data: 要更新的日程数据
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 更新后的日程信息，或None如果不存在或无权限访问
        """
        schedule = self.get_schedule(schedule_id, user_id)
        if not schedule:
            return None
        
        return self.schedule_repo.update_schedule(user_id, schedule_id, schedule_data)
    
    def delete_schedule(self, schedule_id, user_id):
        """删除日程
        
        Args:
            schedule_id: 日程ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            bool: 删除是否成功
        """
        schedule = self.get_schedule(schedule_id, user_id)
        if not schedule:
            return False
        
        return self.schedule_repo.delete_schedule(user_id, schedule_id)
