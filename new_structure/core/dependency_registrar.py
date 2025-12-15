#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
依赖注册模块

注册所有必要的依赖项。
"""

from .dependency_injector import get_injector

# 导入需要注册的依赖项
from ..data.repositories.todo_repository import TodoRepository
from ..data.repositories.schedule_repository import ScheduleRepository
from ..data.repositories.conversation_repository import ConversationRepository

from ..data.storage.todo_storage import TodoStorage
from ..data.storage.schedule_storage import ScheduleStorage
from ..data.storage.conversation_storage import ConversationStorage

from ..data.storage.optimized_storage import OptimizedStorage
from ..data.storage.storage_factory import StorageFactory

from ..logger.advanced_logger import AdvancedLogger
from ..logger.logger_config import logger_config

def register_dependencies():
    """注册所有依赖项"""
    injector = get_injector()
    
    # 注册存储相关依赖
    injector.register_module("data.storage", {
        "todo_storage": TodoStorage,
        "schedule_storage": ScheduleStorage,
        "conversation_storage": ConversationStorage,
        "optimized_storage": OptimizedStorage,
        "storage_factory": StorageFactory
    })
    
    # 注册存储库相关依赖
    injector.register_module("data.repositories", {
        "todo_repository": TodoRepository,
        "schedule_repository": ScheduleRepository,
        "conversation_repository": ConversationRepository
    })
    
    # 注册日志相关依赖
    injector.register("logger.advanced_logger", AdvancedLogger)
    injector.register("logger.logger_config", logger_config, singleton=False)

# 自动注册依赖项
register_dependencies()