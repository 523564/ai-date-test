#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项服务类

封装待办事项的核心业务逻辑，提供更高级别的服务接口。
"""

from ..core.dependency_injector import inject
from datetime import datetime

class TodoService:
    """待办事项服务类"""
    
    def __init__(self, repository=None, data_dir="data/todo", user_id=None):
        """初始化待办事项服务
        
        Args:
            repository: 待办事项存储库实例（可选，用于依赖注入）
            data_dir: 数据存储目录（当repository为None时使用）
            user_id: 用户ID（当repository为None时使用）
        """
        if repository:
            self.repository = repository
        else:
            # 使用依赖注入获取存储库实例
            self.repository = inject("data.repositories.todo_repository", data_dir=data_dir, user_id=user_id)
    
    def create_todo(self, title, description="", priority="medium", due_date=None, tags=None):
        """创建待办事项
        
        Args:
            title: 标题
            description: 描述
            priority: 优先级 (high/medium/low)
            due_date: 截止日期
            tags: 标签列表
        
        Returns:
            dict: 创建的待办事项信息
        """
        # 验证输入
        if not title:
            return {"success": False, "message": "标题不能为空"}
        
        if priority not in ["high", "medium", "low"]:
            return {"success": False, "message": "优先级必须是 high/medium/low"}
        
        if due_date:
            try:
                datetime.fromisoformat(due_date)
            except ValueError:
                return {"success": False, "message": "无效的日期格式"}
        
        # 创建待办事项
        todo = self.repository.create_todo(title, description, priority, due_date, tags)
        
        if todo:
            return {"success": True, "message": "待办事项创建成功", "todo": todo.to_dict()}
        return {"success": False, "message": "待办事项创建失败"}
    
    def get_all_todos(self):
        """获取所有待办事项
        
        Returns:
            dict: 待办事项列表
        """
        todos = self.repository.get_all()
        return {
            "success": True, 
            "message": "获取待办事项成功", 
            "todos": [todo.to_dict() for todo in todos]
        }
    
    def get_pending_todos(self):
        """获取所有待处理的待办事项
        
        Returns:
            dict: 待办事项列表
        """
        todos = self.repository.get_pending_todos()
        return {
            "success": True, 
            "message": "获取待处理待办事项成功", 
            "todos": [todo.to_dict() for todo in todos]
        }
    
    def get_completed_todos(self):
        """获取所有已完成的待办事项
        
        Returns:
            dict: 待办事项列表
        """
        todos = self.repository.get_completed_todos()
        return {
            "success": True, 
            "message": "获取已完成待办事项成功", 
            "todos": [todo.to_dict() for todo in todos]
        }
    
    def get_high_priority_todos(self):
        """获取所有高优先级的待办事项
        
        Returns:
            dict: 待办事项列表
        """
        todos = self.repository.get_high_priority_todos()
        return {
            "success": True, 
            "message": "获取高优先级待办事项成功", 
            "todos": [todo.to_dict() for todo in todos]
        }
    
    def complete_todo(self, todo_id):
        """完成待办事项
        
        Args:
            todo_id: 待办事项ID
        
        Returns:
            dict: 操作结果
        """
        success = self.repository.mark_as_completed(todo_id)
        if success:
            return {"success": True, "message": "待办事项已完成"}
        return {"success": False, "message": "完成待办事项失败"}
    
    def uncomplete_todo(self, todo_id):
        """将待办事项标记为未完成
        
        Args:
            todo_id: 待办事项ID
        
        Returns:
            dict: 操作结果
        """
        success = self.repository.mark_as_pending(todo_id)
        if success:
            return {"success": True, "message": "待办事项已标记为未完成"}
        return {"success": False, "message": "标记待办事项失败"}
    
    def get_overdue_todos(self):
        """获取所有逾期的待办事项
        
        Returns:
            dict: 待办事项列表
        """
        todos = self.repository.get_overdue_todos()
        return {
            "success": True, 
            "message": "获取逾期待办事项成功", 
            "todos": [todo.to_dict() for todo in todos]
        }