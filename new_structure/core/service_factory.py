#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务工厂类

统一管理和创建各种服务实例。
"""

from .dependency_injector import inject

class ServiceFactory:
    """服务工厂类"""
    
    @staticmethod
    def create_todo_service(repository=None, **kwargs):
        """创建待办事项服务实例
        
        Args:
            repository: 待办事项存储库实例（可选，用于依赖注入）
            **kwargs: 其他参数
        
        Returns:
            TodoService: 待办事项服务实例
        """
        from ..services.todo_service import TodoService
        return TodoService(repository=repository, **kwargs)
    
    @staticmethod
    def create_schedule_service(repository=None, **kwargs):
        """创建日程安排服务实例
        
        Args:
            repository: 日程安排存储库实例（可选，用于依赖注入）
            **kwargs: 其他参数
        
        Returns:
            ScheduleService: 日程安排服务实例
        """
        from ..services.schedule_service import ScheduleService
        return ScheduleService(repository=repository, **kwargs)
    
    @staticmethod
    def create_conversation_service(repository=None, **kwargs):
        """创建对话服务实例
        
        Args:
            repository: 对话存储库实例（可选，用于依赖注入）
            **kwargs: 其他参数
        
        Returns:
            ConversationService: 对话服务实例
        """
        from ..services.conversation_service import ConversationService
        return ConversationService(repository=repository, **kwargs)
    
    @staticmethod
    def get_service(service_name, **kwargs):
        """根据服务名称获取服务实例
        
        Args:
            service_name: 服务名称
            **kwargs: 其他参数
        
        Returns:
            service: 服务实例
        """
        if service_name == "todo":
            return ServiceFactory.create_todo_service(**kwargs)
        elif service_name == "schedule":
            return ServiceFactory.create_schedule_service(**kwargs)
        elif service_name == "conversation":
            return ServiceFactory.create_conversation_service(**kwargs)
        else:
            raise ValueError(f"不支持的服务类型: {service_name}")