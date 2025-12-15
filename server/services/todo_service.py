#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项服务类

负责处理待办事项的业务逻辑，包括待办事项的创建、查询、更新和删除操作。
"""


class TodoService:
    """待办事项服务类
    
    处理待办事项相关的业务逻辑，依赖于TodoRepository实例。
    """
    
    def __init__(self, todo_repo):
        """初始化待办事项服务
        
        Args:
            todo_repo: TodoRepository实例
        """
        self.todo_repo = todo_repo
    
    def create_todo(self, todo_data, user_id):
        """创建新待办事项
        
        Args:
            todo_data: 待办事项数据
            user_id: 用户ID
            
        Returns:
            dict: 创建的待办事项信息
        """
        if not todo_data.get("title"):
            raise ValueError("待办事项标题是必填项")
        
        return self.todo_repo.create_todo(user_id, todo_data)
    
    def get_todo(self, todo_id, user_id):
        """获取待办事项详情
        
        Args:
            todo_id: 待办事项ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 待办事项信息，或None如果不存在或无权限访问
        """
        todo = self.todo_repo.get_todo_by_id(user_id, todo_id)
        if not todo or todo["user_id"] != user_id:
            return None
        return todo
    
    def get_user_todos(self, user_id, completed=None):
        """获取用户的待办事项
        
        Args:
            user_id: 用户ID
            completed: 可选，过滤已完成或未完成的待办事项
            
        Returns:
            list: 用户的待办事项列表
        """
        return self.todo_repo.get_user_todos(user_id, completed)
    
    def update_todo(self, todo_id, todo_data, user_id):
        """更新待办事项
        
        Args:
            todo_id: 待办事项ID
            todo_data: 要更新的待办事项数据
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 更新后的待办事项信息，或None如果不存在或无权限访问
        """
        todo = self.get_todo(todo_id, user_id)
        if not todo:
            return None
        
        return self.todo_repo.update_todo(user_id, todo_id, todo_data)
    
    def update_todo_status(self, todo_id, completed, user_id):
        """更新待办事项的完成状态
        
        Args:
            todo_id: 待办事项ID
            completed: 完成状态
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 更新后的待办事项信息，或None如果不存在或无权限访问
        """
        todo = self.get_todo(todo_id, user_id)
        if not todo:
            return None
        
        return self.todo_repo.update_todo_status(user_id, todo_id, completed)
    
    def delete_todo(self, todo_id, user_id):
        """删除待办事项
        
        Args:
            todo_id: 待办事项ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            bool: 删除是否成功
        """
        todo = self.get_todo(todo_id, user_id)
        if not todo:
            return False
        
        return self.todo_repo.delete_todo(user_id, todo_id)
