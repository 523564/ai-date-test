#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程数据适配器模块

该模块提供了旧版ScheduleManager接口与新版存储系统之间的适配器，实现了：
1. 兼容旧版接口的数据处理方法
2. 新版存储系统的访问和使用
3. 缓存机制以提高性能
4. 数据格式转换和兼容
"""

import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Tuple, Optional

# 导入新版存储系统
from ..models.schedule_model import ScheduleModel
from ..storage.schedule_storage import ScheduleStorage
from ..storage.optimized_storage import OptimizedStorage

class ScheduleDataAdapter:
    """日程数据适配器
    
    实现旧版ScheduleManager接口与新版存储系统之间的适配，
    提供兼容的API并利用新版存储系统的性能优化。
    """
    
    def __init__(self, data_dir: str = "data/schedule", logger=None):
        """初始化适配器
        
        Args:
            data_dir: 数据存储目录
            logger: 日志对象
        """
        self.data_dir = data_dir
        self.logger = logger
        self._storage_cache = {}  # 用户存储实例缓存
        self._data_cache = {}  # 日程数据缓存
        
    def _get_user_id(self, user_identifier: str) -> str:
        """从用户标识符中提取用户ID
        
        Args:
            user_identifier: 用户标识符（可以是session_id或用户名）
            
        Returns:
            str: 提取的用户ID
        """
        # 从session_id中提取用户名或直接使用用户名
        if isinstance(user_identifier, str) and "_" in user_identifier:
            return user_identifier.split("_")[0]
        return user_identifier
    
    def _get_storage(self, user_id: str) -> ScheduleStorage:
        """获取用户的存储实例
        
        Args:
            user_id: 用户ID
            
        Returns:
            ScheduleStorage: 存储实例
        """
        if user_id not in self._storage_cache:
            self._storage_cache[user_id] = ScheduleStorage(
                data_dir=self.data_dir,
                user_id=user_id
            )
        return self._storage_cache[user_id]
    
    def load_schedules(self, user_identifier: str) -> List[Dict]:
        """加载用户日程数据
        
        Args:
            user_identifier: 用户标识符
            
        Returns:
            List[Dict]: 日程数据列表
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 从存储中获取所有日程
            schedules = storage.get_all()
            
            # 转换为字典格式
            result = []
            for schedule in schedules:
                schedule_dict = schedule.to_dict()
                # 确保字段兼容性
                if "created_at" not in schedule_dict:
                    schedule_dict["created_at"] = schedule_dict.get("updated_at", datetime.now().isoformat())
                result.append(schedule_dict)
            
            return result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"加载日程失败: {e}", user_identifier)
            return []
    
    def save_schedules(self, user_identifier: str, schedules: List[Dict]) -> bool:
        """保存用户日程数据
        
        Args:
            user_identifier: 用户标识符
            schedules: 日程数据列表
            
        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 批量处理日程数据
            for schedule_data in schedules:
                # 检查是否已有该ID的日程
                existing_schedule = storage.get_by_id(schedule_data.get("id"))
                
                if existing_schedule:
                    # 更新现有日程
                    updated_schedule = ScheduleModel.from_dict(schedule_data)
                    storage.update(schedule_data.get("id"), updated_schedule.to_dict())
                else:
                    # 创建新日程
                    new_schedule = ScheduleModel.from_dict(schedule_data)
                    storage.create(new_schedule.to_dict())
            

            return True
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"保存日程失败: {e}", user_identifier)
            return False
    
    def create_schedule(self, user_identifier: str, schedule_data: Dict) -> Tuple[bool, Optional[Dict]]:
        """创建新日程
        
        Args:
            user_identifier: 用户标识符
            schedule_data: 日程数据
            
        Returns:
            Tuple[bool, Optional[Dict]]: (创建成功标志, 创建的日程数据)
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 设置用户ID
            schedule_data["user_id"] = user_id
            
            # 创建新日程
            new_schedule = ScheduleModel.from_dict(schedule_data)
            storage.create(new_schedule)
            

            
            result = new_schedule.to_dict()
            
            # 获取用户名
            username = user_identifier
            if "_" in user_identifier:
                username = user_identifier.split("_")[0]
            
            if self.logger:
                self.logger.log("info", f"用户 {username} 创建了新日程：{schedule_data.get('title')}", username)
            
            return True, result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"创建日程失败: {e}", user_identifier)
            return False, None
    
    def update_schedule(self, user_identifier: str, schedule_id: str, schedule_data: Dict) -> Tuple[bool, Optional[Dict]]:
        """更新日程信息
        
        Args:
            user_identifier: 用户标识符
            schedule_id: 要更新的日程ID
            schedule_data: 更新后的日程数据
            
        Returns:
            Tuple[bool, Optional[Dict]]: (更新成功标志, 更新后的日程数据)
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 设置用户ID
            schedule_data["user_id"] = user_id
            
            # 更新日程
            updated_schedule = storage.update(schedule_id, schedule_data)
            
            if updated_schedule:

                
                result = updated_schedule.to_dict()
                
                # 获取用户名
                username = user_identifier
                if "_" in user_identifier:
                    username = user_identifier.split("_")[0]
                
                if self.logger:
                    self.logger.log("info", f"用户 {username} 更新了日程：{result.get('title')}", username)
                
                return True, result
            else:
                # 获取用户名
                username = user_identifier
                if "_" in user_identifier:
                    username = user_identifier.split("_")[0]
                
                if self.logger:
                    self.logger.log("warning", f"用户 {username} 更新日程失败：找不到日程ID {schedule_id}", username)
                return False, None
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"更新日程失败: {e}", user_identifier)
            return False, None
    
    def delete_schedule(self, user_identifier: str, schedule_id: str) -> bool:
        """删除指定ID的日程
        
        Args:
            user_identifier: 用户标识符
            schedule_id: 要删除的日程ID
            
        Returns:
            bool: 删除成功返回True，失败返回False
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 获取要删除的日程标题
            schedule_title = "未知日程"
            schedule = storage.get_by_id(schedule_id)
            if schedule:
                schedule_title = schedule.title
            
            # 删除日程
            success = storage.delete(schedule_id)
            
            if success:

                
                # 获取用户名
                username = user_identifier
                if "_" in user_identifier:
                    username = user_identifier.split("_")[0]
                
                if self.logger:
                    self.logger.log("info", f"用户 {username} 删除了日程：{schedule_title}", username)
            else:
                # 获取用户名
                username = user_identifier
                if "_" in user_identifier:
                    username = user_identifier.split("_")[0]
                
                if self.logger:
                    self.logger.log("error", f"用户 {username} 删除日程失败：{schedule_title}", username)
            
            return success
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"删除日程失败: {e}", user_identifier)
            return False
    
    def get_schedules_by_date(self, user_identifier: str, date_str: str) -> List[Dict]:
        """获取指定日期的所有日程
        
        Args:
            user_identifier: 用户标识符
            date_str: 日期字符串
            
        Returns:
            List[Dict]: 指定日期的日程列表
        """
        try:
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 获取所有日程
            all_schedules = storage.get_all()
            
            # 筛选并排序
            result = []
            for schedule in all_schedules:
                if date_str in schedule.start_time:
                    result.append(schedule.to_dict())
            
            # 按开始时间排序
            result.sort(key=lambda x: x["start_time"])
            
            return result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"按日期获取日程失败: {e}", user_identifier)
            return []
    
    def search_schedules(self, user_identifier: str, keyword: str) -> List[Dict]:
        """根据关键字搜索日程
        
        Args:
            user_identifier: 用户标识符
            keyword: 搜索关键字
            
        Returns:
            List[Dict]: 搜索结果列表
        """
        try:
            if not keyword or not keyword.strip():
                return self.load_schedules(user_identifier)
            
            user_id = self._get_user_id(user_identifier)
            storage = self._get_storage(user_id)
            
            # 获取所有日程
            all_schedules = storage.get_all()
            
            keyword = keyword.lower()
            result = []
            
            for schedule in all_schedules:
                title = schedule.title.lower()
                description = schedule.description.lower()
                location = schedule.location.lower()
                
                if keyword in title or keyword in description or keyword in location:
                    result.append(schedule.to_dict())
            
            return result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"搜索日程失败: {e}", user_identifier)
            return []