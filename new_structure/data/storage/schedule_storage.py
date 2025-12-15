#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程安排存储类

提供日程安排的持久化存储功能。
"""

import os
from .base_storage import BaseStorage
from ..models.schedule_model import ScheduleModel

class ScheduleStorage(BaseStorage):
    """日程安排存储类"""
    
    def __init__(self, data_dir="data/schedule", user_id=None):
        """初始化日程安排存储
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID，用于创建用户专属存储文件
        """
        if user_id:
            file_name = f"schedule_{user_id}.json"
        else:
            file_name = "schedule_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        super().__init__(file_path, ScheduleModel)
    
    def get_by_date_range(self, start_date, end_date):
        """根据日期范围获取日程安排"""
        from datetime import datetime
        return self.get_all(
            filter_func=lambda x: 
                x['start_time'] >= start_date and 
                x['start_time'] <= end_date
        )
    
    def get_upcoming(self, days=7):
        """获取未来几天的日程安排"""
        from datetime import datetime, timedelta
        end_date = (datetime.now() + timedelta(days=days)).isoformat()
        return self.get_all(
            filter_func=lambda x: x['start_time'] >= datetime.now().isoformat() and x['start_time'] <= end_date
        )