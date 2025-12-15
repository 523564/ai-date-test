#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程存储类

负责日程数据的持久化存储，使用JSON文件格式。
"""

import json
import os
import datetime
import uuid
from filelock import FileLock


class ScheduleStorage:
    """日程存储类
    
    使用JSON文件存储日程数据，支持用户特定的日程数据分离。
    """
    
    def __init__(self, data_dir="data/schedule"):
        """初始化日程存储
        
        Args:
            data_dir: 数据存储目录
        """
        self.data_dir = data_dir
        
        # 添加缓存机制，使用字典存储每个用户的数据
        self._user_cache = {}
        self._cache_ttl = 60  # 缓存有效期60秒
        
        # 确保数据目录存在
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def _get_schedule_file(self, user_id):
        """获取用户的日程文件路径
        
        Args:
            user_id: 用户ID
            
        Returns:
            str: 日程文件路径
        """
        return os.path.join(self.data_dir, f"schedule_{user_id}.json")
    
    def _load_schedules(self, user_id):
        """加载用户的日程数据
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 包含用户所有日程的字典
        """
        # 检查用户缓存是否有效
        now = datetime.datetime.now()
        if user_id in self._user_cache:
            cache_entry = self._user_cache[user_id]
            if (now - cache_entry["last_updated"]).total_seconds() < self._cache_ttl:
                return cache_entry["data"]
        
        file_path = self._get_schedule_file(user_id)
        lock_file = f"{file_path}.lock"
        lock = FileLock(lock_file)
        
        # 如果文件不存在，返回空数据
        if not os.path.exists(file_path):
            data = {
                "schedules": {},
                "last_updated": datetime.datetime.now().isoformat()
            }
            # 缓存空数据
            self._user_cache[user_id] = {
                "data": data,
                "last_updated": now
            }
            return data
        
        with lock:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 更新缓存
                self._user_cache[user_id] = {
                    "data": data,
                    "last_updated": now
                }
                return data
    
    def _save_schedules(self, user_id, data):
        """保存用户的日程数据
        
        Args:
            user_id: 用户ID
            data: 要保存的日程数据
        """
        file_path = self._get_schedule_file(user_id)
        lock_file = f"{file_path}.lock"
        lock = FileLock(lock_file)
        
        with lock:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4, default=str)
            # 清空该用户的缓存，确保下次加载时获取最新数据
            if user_id in self._user_cache:
                del self._user_cache[user_id]
    
    def get_user_schedules(self, user_id):
        """获取用户的所有日程
        
        Args:
            user_id: 用户ID
            
        Returns:
            list: 日程列表
        """
        data = self._load_schedules(user_id)
        return list(data["schedules"].values())
    
    def get_schedule(self, user_id, schedule_id):
        """获取用户的单个日程
        
        Args:
            user_id: 用户ID
            schedule_id: 日程ID
            
        Returns:
            dict: 日程信息，或None如果不存在
        """
        data = self._load_schedules(user_id)
        return data["schedules"].get(schedule_id)
    
    def save_schedule(self, schedule):
        """保存日程
        
        Args:
            schedule: 要保存的日程信息
        """
        user_id = schedule["user_id"]
        data = self._load_schedules(user_id)
        data["schedules"][schedule["schedule_id"]] = schedule
        data["last_updated"] = datetime.datetime.now().isoformat()
        self._save_schedules(user_id, data)
    
    def delete_schedule(self, user_id, schedule_id):
        """删除日程
        
        Args:
            user_id: 用户ID
            schedule_id: 要删除的日程ID
            
        Returns:
            bool: 删除是否成功
        """
        data = self._load_schedules(user_id)
        if schedule_id in data["schedules"]:
            del data["schedules"][schedule_id]
            data["last_updated"] = datetime.datetime.now().isoformat()
            self._save_schedules(user_id, data)
            return True
        return False
    
    def create_schedule(self, user_id, schedule_data):
        """创建新日程
        
        Args:
            user_id: 用户ID
            schedule_data: 日程数据
            
        Returns:
            dict: 创建的日程信息
        """
        # 生成唯一的日程ID
        schedule_id = str(uuid.uuid4())
        
        # 创建日程对象
        schedule = {
            "schedule_id": schedule_id,
            "user_id": user_id,
            "title": schedule_data.get("title", ""),
            "description": schedule_data.get("description", ""),
            "start_time": schedule_data.get("start_time"),
            "end_time": schedule_data.get("end_time"),
            "location": schedule_data.get("location", ""),
            "created_at": datetime.datetime.now().isoformat(),
            "updated_at": datetime.datetime.now().isoformat()
        }
        
        # 保存日程
        self.save_schedule(schedule)
        
        return schedule
