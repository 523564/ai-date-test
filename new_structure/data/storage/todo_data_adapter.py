#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项数据适配器

提供与旧todo_data.py兼容的接口，同时使用新的存储系统和缓存机制，提高性能。
"""

import os
import json
import uuid
from datetime import datetime
from ...utils.cache.cache_manager import get_cache
from .todo_storage import TodoStorage
from .optimized_storage import OptimizedStorage
from ..models.todo_model import TodoModel

class TodoDataAdapter:
    """待办事项数据适配器，兼容旧的todo_data.py接口"""
    
    def __init__(self, auth=None, logger=None, use_optimized=True):
        """初始化适配器
        
        Args:
            auth: 用户认证对象
            logger: 日志对象
            use_optimized: 是否使用优化的存储（批处理和异步I/O）
        """
        self.auth = auth
        self.logger = logger
        self.use_optimized = use_optimized
        self.storage_instances = {}  # 缓存不同用户的存储实例
        self.cache = get_cache("todo_cache", cache_type="lru", max_size=100)  # 创建LRU缓存
    
    def _get_storage_instance(self, user_identifier):
        """获取用户的存储实例
        
        Args:
            user_identifier: 用户标识符（session_id或用户名）
            
        Returns:
            TodoStorage或OptimizedStorage实例
        """
        # 从session_id中提取用户名
        username = user_identifier
        if isinstance(user_identifier, str) and "_" in user_identifier and self.auth:
            valid, username = self.auth.validate_session(user_identifier)
            if not valid:
                username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
        
        # 如果已经创建了存储实例，直接返回
        if username in self.storage_instances:
            return self.storage_instances[username]
        
        # 创建新的存储实例
        data_dir = "data/todo"
        if self.use_optimized:
            # 使用优化的存储类
            storage = OptimizedStorage(
                file_path=os.path.join(data_dir, f"todo_{username}.json"),
                model_class=TodoModel,
                batch_size=20,  # 增加批处理大小
                flush_interval=10  # 延长刷新间隔
            )
        else:
            # 使用普通存储类
            storage = TodoStorage(data_dir=data_dir, user_id=username)
        
        # 缓存存储实例
        self.storage_instances[username] = storage
        return storage
    
    def _get_username_from_identifier(self, user_identifier):
        """从用户标识符中获取用户名
        
        Args:
            user_identifier: 用户标识符（session_id或用户名）
            
        Returns:
            str: 用户名
        """
        if self.auth:
            try:
                valid, username = self.auth.validate_session(user_identifier)
                if valid:
                    return username
            except Exception:
                pass
        return user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
    
    def load_todos(self, user_identifier):
        """加载用户待办事项数据，支持缓存
        
        Args:
            user_identifier: 用户标识符
            
        Returns:
            list: 待办事项列表
        """
        cache_key = f"todos_{user_identifier}"
        
        # 尝试从缓存获取
        cached_todos = self.cache.get(cache_key)
        if cached_todos:
            return cached_todos
        
        try:
            storage = self._get_storage_instance(user_identifier)
            todos = storage.get_all()
            
            # 转换为旧格式
            result = [todo.to_dict() for todo in todos]
            
            # 缓存结果
            self.cache.set(cache_key, result)
            
            return result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"加载待办事项失败: {e}", user_identifier)
            return []
    
    def save_todos(self, user_identifier, todos):
        """保存用户待办事项，使用优化的存储
        
        Args:
            user_identifier: 用户标识符
            todos: 待办事项列表
            
        Returns:
            bool: 保存成功返回True
        """
        try:
            storage = self._get_storage_instance(user_identifier)
            username = self._get_username_from_identifier(user_identifier)
            
            # 清空现有数据
            storage.data = []  # 直接操作内存数据，减少I/O
            
            # 批量创建新数据
            for todo_data in todos:
                todo = TodoModel.from_dict(todo_data)
                todo.user_id = username  # 确保用户ID正确
                storage.create(todo)
            
            # 强制刷新，确保数据持久化
            if hasattr(storage, 'flush'):
                storage.flush()
            
            # 清除缓存
            cache_key = f"todos_{user_identifier}"
            self.cache.delete(cache_key)
            
            return True
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"保存待办事项失败: {e}", user_identifier)
            return False
    
    def create_todo(self, user_identifier, todo_data):
        """创建新待办事项
        
        Args:
            user_identifier: 用户标识符
            todo_data: 待办事项数据
            
        Returns:
            tuple: (bool, dict)
        """
        try:
            storage = self._get_storage_instance(user_identifier)
            username = self._get_username_from_identifier(user_identifier)
            
            # 创建待办事项模型
            todo = TodoModel(
                title=todo_data.get("title", ""),
                description=todo_data.get("description", ""),
                due_date=todo_data.get("due_date", datetime.now().isoformat()),
                priority=todo_data.get("priority", "medium"),
                user_id=username
            )
            
            # 保存到存储
            success = storage.create(todo)
            
            if success:
                # 记录日志
                if self.logger:
                    self.logger.log("info", f"用户 {username} 创建了新待办事项：{todo_data.get('title')}", username)
                
                # 清除缓存
                cache_key = f"todos_{user_identifier}"
                self.cache.delete(cache_key)
                
                return success, todo.to_dict()
            else:
                return False, None
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"创建待办事项失败: {e}", user_identifier)
            return False, None
    
    def update_todo(self, user_identifier, todo_id, todo_data):
        """更新待办事项
        
        Args:
            user_identifier: 用户标识符
            todo_id: 待办事项ID
            todo_data: 要更新的数据
            
        Returns:
            tuple: (bool, dict)
        """
        try:
            storage = self._get_storage_instance(user_identifier)
            username = self._get_username_from_identifier(user_identifier)
            
            # 更新待办事项
            success = storage.update(todo_id, **todo_data)
            
            if success:
                # 获取更新后的待办事项
                updated_todo = storage.get_by_id(todo_id)
                
                # 记录日志
                if self.logger:
                    self.logger.log("info", f"用户 {username} 更新了待办事项：{updated_todo.title if updated_todo else '未知'}", username)
                
                # 清除缓存
                cache_key = f"todos_{user_identifier}"
                self.cache.delete(cache_key)
                
                return success, updated_todo.to_dict() if updated_todo else None
            else:
                # 记录失败日志
                if self.logger:
                    self.logger.log("warning", f"用户 {username} 更新待办事项失败：找不到待办事项ID {todo_id}", username)
                return False, None
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"更新待办事项失败: {e}", user_identifier)
            return False, None
    
    def complete_todo(self, user_identifier, todo_id):
        """标记待办事项为已完成
        
        Args:
            user_identifier: 用户标识符
            todo_id: 待办事项ID
            
        Returns:
            bool: 操作成功返回True
        """
        success, _ = self.update_todo(user_identifier, todo_id, {"status": "completed"})
        return success
    
    def delete_todo(self, user_identifier, todo_id):
        """删除待办事项
        
        Args:
            user_identifier: 用户标识符
            todo_id: 待办事项ID
            
        Returns:
            bool: 删除成功返回True
        """
        try:
            storage = self._get_storage_instance(user_identifier)
            username = self._get_username_from_identifier(user_identifier)
            
            # 获取待办事项标题用于日志
            todo = storage.get_by_id(todo_id)
            todo_title = todo.title if todo else "未知待办事项"
            
            # 删除待办事项
            success = storage.delete(todo_id)
            
            if success:
                # 记录日志
                if self.logger:
                    self.logger.log("info", f"用户 {username} 删除了待办事项：{todo_title}", username)
                
                # 清除缓存
                cache_key = f"todos_{user_identifier}"
                self.cache.delete(cache_key)
                
            else:
                # 记录失败日志
                if self.logger:
                    self.logger.log("error", f"用户 {username} 删除待办事项失败：{todo_title}", username)
            
            return success
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"删除待办事项失败: {e}", user_identifier)
            return False
    
    def get_todos_by_status(self, user_identifier, status):
        """根据状态获取待办事项，使用缓存
        
        Args:
            user_identifier: 用户标识符
            status: 待办事项状态
            
        Returns:
            list: 待办事项列表
        """
        cache_key = f"todos_{user_identifier}_{status}"
        
        # 尝试从缓存获取
        cached_todos = self.cache.get(cache_key)
        if cached_todos:
            return cached_todos
        
        # 从主缓存获取所有待办事项
        all_todos = self.load_todos(user_identifier)
        
        # 过滤状态
        result = [todo for todo in all_todos if todo.get("status") == status]
        
        # 缓存结果
        self.cache.set(cache_key, result)
        
        return result
    
    def get_todos_by_priority(self, user_identifier, priority):
        """根据优先级获取待办事项，使用缓存
        
        Args:
            user_identifier: 用户标识符
            priority: 待办事项优先级
            
        Returns:
            list: 待办事项列表
        """
        cache_key = f"todos_{user_identifier}_priority_{priority}"
        
        # 尝试从缓存获取
        cached_todos = self.cache.get(cache_key)
        if cached_todos:
            return cached_todos
        
        # 从主缓存获取所有待办事项
        all_todos = self.load_todos(user_identifier)
        
        # 过滤优先级
        result = [todo for todo in all_todos if todo.get("priority") == priority]
        
        # 缓存结果
        self.cache.set(cache_key, result)
        
        return result
    
    def search_todos(self, user_identifier, keyword):
        """根据关键字搜索待办事项，优化搜索性能
        
        Args:
            user_identifier: 用户标识符
            keyword: 搜索关键字
            
        Returns:
            list: 搜索结果列表
        """
        if not keyword:
            return self.load_todos(user_identifier)
        
        cache_key = f"todos_{user_identifier}_search_{keyword.lower()}"
        
        # 尝试从缓存获取
        cached_todos = self.cache.get(cache_key)
        if cached_todos:
            return cached_todos
        
        # 从主缓存获取所有待办事项
        all_todos = self.load_todos(user_identifier)
        
        # 优化的搜索算法
        keyword = keyword.lower()
        result = []
        
        for todo in all_todos:
            title = todo.get("title", "").lower()
            description = todo.get("description", "").lower()
            
            if keyword in title or keyword in description:
                result.append(todo)
        
        # 缓存结果
        self.cache.set(cache_key, result)
        
        return result