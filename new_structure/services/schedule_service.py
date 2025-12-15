#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程安排服务类

封装日程安排的核心业务逻辑，提供更高级别的服务接口。
"""

from ..core.dependency_injector import inject
from datetime import datetime

class ScheduleService:
    """日程安排服务类"""
    
    def __init__(self, repository=None, data_dir="data/schedule", user_id=None):
        """初始化日程安排服务
        
        Args:
            repository: 日程安排存储库实例（可选，用于依赖注入）
            data_dir: 数据存储目录（当repository为None时使用）
            user_id: 用户ID（当repository为None时使用）
        """
        if repository:
            self.repository = repository
        else:
            # 使用依赖注入获取存储库实例
            self.repository = inject("data.repositories.schedule_repository", data_dir=data_dir, user_id=user_id)
    
    def create_schedule(self, title, start_time, end_time, location="", description="", attendees=None, is_recurring=False):
        """创建日程安排
        
        Args:
            title: 标题
            start_time: 开始时间
            end_time: 结束时间
            location: 地点
            description: 描述
            attendees: 参与者
            is_recurring: 是否重复
        
        Returns:
            dict: 创建的日程安排信息
        """
        # 验证输入
        if not title:
            return {"success": False, "message": "标题不能为空"}
        
        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
        except ValueError:
            return {"success": False, "message": "无效的时间格式"}
        
        if start >= end:
            return {"success": False, "message": "开始时间必须早于结束时间"}
        
        # 检查时间冲突
        conflicts = self.repository.get_overlapping_schedule(start_time, end_time)
        if conflicts:
            return {"success": False, "message": "日程安排与现有日程冲突"}
        
        # 创建日程安排
        schedule = self.repository.create_schedule(
            title=title,
            start_time=start_time,
            end_time=end_time,
            location=location,
            description=description,
            attendees=attendees,
            is_recurring=is_recurring
        )
        
        if schedule:
            return {"success": True, "message": "日程安排创建成功", "schedule": schedule.to_dict()}
        return {"success": False, "message": "日程安排创建失败"}
    
    def get_all_schedules(self):
        """获取所有日程安排
        
        Returns:
            dict: 日程安排列表
        """
        schedules = self.repository.get_all()
        return {
            "success": True, 
            "message": "获取日程安排成功", 
            "schedules": [schedule.to_dict() for schedule in schedules]
        }
    
    def get_schedule_by_date(self, date):
        """获取指定日期的日程安排
        
        Args:
            date: 日期 (datetime.date对象)
        
        Returns:
            dict: 日程安排列表
        """
        schedules = self.repository.get_schedule_by_date(date)
        return {
            "success": True, 
            "message": f"获取{date.strftime('%Y-%m-%d')}的日程安排成功", 
            "schedules": [schedule.to_dict() for schedule in schedules]
        }
    
    def get_schedule_by_date_range(self, start_date, end_date):
        """获取日期范围内的日程安排
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            dict: 日程安排列表
        """
        schedules = self.repository.get_schedule_by_date_range(start_date, end_date)
        return {
            "success": True, 
            "message": f"获取日期范围内的日程安排成功", 
            "schedules": [schedule.to_dict() for schedule in schedules]
        }
    
    def get_upcoming_schedule(self, days=7):
        """获取未来几天的日程安排
        
        Args:
            days: 天数
        
        Returns:
            dict: 日程安排列表
        """
        schedules = self.repository.get_upcoming_schedule(days=days)
        return {
            "success": True, 
            "message": f"获取未来{days}天的日程安排成功", 
            "schedules": [schedule.to_dict() for schedule in schedules]
        }