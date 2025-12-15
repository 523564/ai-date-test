#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级日志管理器

提供详细的错误信息、日志级别控制、日志文件滚动等功能。
"""

import logging
import logging.handlers
import os
import sys
import traceback
from datetime import datetime

class AdvancedLogger:
    """高级日志管理器"""
    
    def __init__(self, name, log_dir="logs", log_file="application.log", 
                 level=logging.INFO, max_bytes=10*1024*1024, backup_count=5):
        """初始化高级日志管理器
        
        Args:
            name: 日志名称
            log_dir: 日志目录
            log_file: 日志文件名称
            level: 日志级别
            max_bytes: 日志文件最大大小（字节）
            backup_count: 备份日志文件数量
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        
        # 确保日志目录存在
        os.makedirs(log_dir, exist_ok=True)
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s'
        )
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # 创建文件处理器（支持滚动）
        log_path = os.path.join(log_dir, log_file)
        file_handler = logging.handlers.RotatingFileHandler(
            log_path, maxBytes=max_bytes, backupCount=backup_count, encoding='utf-8'
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def debug(self, message, *args, **kwargs):
        """记录调试信息"""
        self.logger.debug(message, *args, **kwargs)
    
    def info(self, message, *args, **kwargs):
        """记录信息"""
        self.logger.info(message, *args, **kwargs)
    
    def warning(self, message, *args, **kwargs):
        """记录警告信息"""
        self.logger.warning(message, *args, **kwargs)
    
    def error(self, message, *args, exc_info=False, **kwargs):
        """记录错误信息
        
        Args:
            message: 错误信息
            *args: 额外参数
            exc_info: 是否包含异常信息（堆栈跟踪）
            **kwargs: 额外关键字参数
        """
        self.logger.error(message, *args, exc_info=exc_info, **kwargs)
    
    def critical(self, message, *args, exc_info=False, **kwargs):
        """记录严重错误信息
        
        Args:
            message: 严重错误信息
            *args: 额外参数
            exc_info: 是否包含异常信息（堆栈跟踪）
            **kwargs: 额外关键字参数
        """
        self.logger.critical(message, *args, exc_info=exc_info, **kwargs)
    
    def exception(self, message, *args, **kwargs):
        """记录异常信息（自动包含堆栈跟踪）
        
        Args:
            message: 异常信息
            *args: 额外参数
            **kwargs: 额外关键字参数
        """
        self.logger.exception(message, *args, **kwargs)
    
    def set_level(self, level):
        """设置日志级别
        
        Args:
            level: 日志级别 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
        """
        self.logger.setLevel(level)
        for handler in self.logger.handlers:
            handler.setLevel(level)
    
    def log_exception(self, e, context=None):
        """记录详细的异常信息
        
        Args:
            e: 异常对象
            context: 上下文信息
        """
        error_message = f"发生异常: {type(e).__name__}: {e}"
        if context:
            error_message += f" | 上下文: {context}"
        
        # 获取完整的堆栈跟踪
        stack_trace = traceback.format_exc()
        
        self.logger.error(f"{error_message}\n堆栈跟踪:\n{stack_trace}")
    
    def log_performance(self, operation, duration_ms, *args, **kwargs):
        """记录性能信息
        
        Args:
            operation: 操作名称
            duration_ms: 持续时间（毫秒）
            *args: 额外参数
            **kwargs: 额外关键字参数
        """
        self.logger.info(f"性能 - {operation}: {duration_ms:.2f}ms", *args, **kwargs)
    
    def log_user_action(self, user_id, action, details=None):
        """记录用户操作
        
        Args:
            user_id: 用户ID
            action: 操作名称
            details: 操作详情
        """
        message = f"用户操作 - 用户ID: {user_id}, 操作: {action}"
        if details:
            message += f", 详情: {details}"
        self.logger.info(message)

# 创建全局日志实例
global_logger = None

def get_logger(name=None, **kwargs):
    """获取日志实例
    
    Args:
        name: 日志名称
        **kwargs: 额外参数
    
    Returns:
        logger: 日志实例
    """
    global global_logger
    if name is None:
        if global_logger is None:
            global_logger = AdvancedLogger("global", **kwargs)
        return global_logger
    return AdvancedLogger(name, **kwargs)