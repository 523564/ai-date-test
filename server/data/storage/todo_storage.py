#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项存储类

负责待办事项数据的持久化存储，使用JSON文件格式。
"""

import json
import os
import datetime
import uuid
from filelock import FileLock


class TodoStorage:
    """待办事项存储类
    
    使用JSON文件存储待办事项数据，支持用户特定的数据分离。
    """
    
    def __init__(self, data_dir="data/todo"):
        """初始化待办事项存储
        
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
    
    def _get_todo_file(self, user_id):
        """获取用户的待办事项文件路径
        
        Args:
            user_id: 用户ID
            
        Returns:
            str: 待办事项文件路径
        """
        return os.path.join(self.data_dir, f"todo_{user_id}.json")
    
    def _load_todos(self, user_id):
        """加载用户的待办事项数据
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 包含用户所有待办事项的字典
        """
        # 检查用户缓存是否有效
        now = datetime.datetime.now()
        if user_id in self._user_cache:
            cache_entry = self._user_cache[user_id]
            if (now - cache_entry["last_updated"]).total_seconds() < self._cache_ttl:
                return cache_entry["data"]
        
        file_path = self._get_todo_file(user_id)
        lock_file = f"{file_path}.lock"
        lock = FileLock(lock_file)
        
        # 如果文件不存在，返回空数据
        if not os.path.exists(file_path):
            data = {
                "todos": {},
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
    
    def _save_todos(self, user_id, data):
        """保存用户的待办事项数据
        
        Args:
            user_id: 用户ID
            data: 要保存的待办事项数据
        """
        file_path = self._get_todo_file(user_id)
        lock_file = f"{file_path}.lock"
        lock = FileLock(lock_file)
        
        with lock:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4, default=str)
            # 清空该用户的缓存，确保下次加载时获取最新数据
            if user_id in self._user_cache:
                del self._user_cache[user_id]
    
    def get_user_todos(self, user_id, completed=None):
        """获取用户的待办事项
        
        Args:
            user_id: 用户ID
            completed: 可选，过滤已完成或未完成的待办事项
            
        Returns:
            list: 待办事项列表
        """
        data = self._load_todos(user_id)
        todos = list(data["todos"].values())
        
        # 如果指定了completed状态，过滤结果
        if completed is not None:
            todos = [todo for todo in todos if todo.get("completed") == completed]
        
        return todos
    
    def get_todo(self, user_id, todo_id):
        """获取用户的单个待办事项
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            
        Returns:
            dict: 待办事项信息，或None如果不存在
        """
        data = self._load_todos(user_id)
        return data["todos"].get(todo_id)
    
    def save_todo(self, todo):
        """保存待办事项
        
        Args:
            todo: 要保存的待办事项信息
        """
        user_id = todo["user_id"]
        data = self._load_todos(user_id)
        data["todos"][todo["todo_id"]] = todo
        data["last_updated"] = datetime.datetime.now().isoformat()
        self._save_todos(user_id, data)
    
    def delete_todo(self, user_id, todo_id):
        """删除待办事项
        
        Args:
            user_id: 用户ID
            todo_id: 要删除的待办事项ID
            
        Returns:
            bool: 删除是否成功
        """
        data = self._load_todos(user_id)
        if todo_id in data["todos"]:
            del data["todos"][todo_id]
            data["last_updated"] = datetime.datetime.now().isoformat()
            self._save_todos(user_id, data)
            return True
        return False
    
    def create_todo(self, user_id, todo_data):
        """创建新待办事项
        
        Args:
            user_id: 用户ID
            todo_data: 待办事项数据
            
        Returns:
            dict: 创建的待办事项信息
        """
        # 生成唯一的待办事项ID
        todo_id = str(uuid.uuid4())
        
        # 创建待办事项对象
        todo = {
            "todo_id": todo_id,
            "user_id": user_id,
            "title": todo_data.get("title", ""),
            "description": todo_data.get("description", ""),
            "due_date": todo_data.get("due_date"),
            "priority": todo_data.get("priority", "medium"),
            "completed": todo_data.get("completed", False),
            "created_at": datetime.datetime.now().isoformat(),
            "updated_at": datetime.datetime.now().isoformat()
        }
        
        # 保存待办事项
        self.save_todo(todo)
        
        return todo
    
    def update_todo_status(self, user_id, todo_id, completed):
        """更新待办事项的完成状态
        
        Args:
            user_id: 用户ID
            todo_id: 待办事项ID
            completed: 完成状态
            
        Returns:
            dict: 更新后的待办事项信息，或None如果不存在
        """
        todo = self.get_todo(user_id, todo_id)
        if todo:
            todo["completed"] = completed
            todo["updated_at"] = datetime.datetime.now().isoformat()
            self.save_todo(todo)
            return todo
        return None
