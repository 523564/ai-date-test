#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志配置文件

定义日志系统的配置选项，方便用户根据需要配置日志。
"""

import logging

# 日志级别配置
LOG_LEVEL = {
    'DEBUG': logging.DEBUG,
    'INFO': logging.INFO,
    'WARNING': logging.WARNING,
    'ERROR': logging.ERROR,
    'CRITICAL': logging.CRITICAL
}

# 默认日志配置
DEFAULT_LOG_CONFIG = {
    'log_dir': 'logs',
    'log_file': 'application.log',
    'level': 'INFO',
    'max_bytes': 10*1024*1024,  # 10MB
    'backup_count': 5
}

# 模块特定日志配置
MODULE_LOG_CONFIG = {
    'core': {
        'log_file': 'core.log',
        'level': 'INFO'
    },
    'data': {
        'log_file': 'data.log',
        'level': 'DEBUG'
    },
    'services': {
        'log_file': 'services.log',
        'level': 'INFO'
    },
    'ui': {
        'log_file': 'ui.log',
        'level': 'INFO'
    },
    'api': {
        'log_file': 'api.log',
        'level': 'DEBUG'
    }
}

# 日志消息格式
LOG_FORMAT = {
    'verbose': '%(asctime)s - %(name)s - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
    'simple': '%(asctime)s - %(levelname)s - %(message)s'
}

def get_module_log_config(module_name):
    """获取模块特定的日志配置
    
    Args:
        module_name: 模块名称
    
    Returns:
        dict: 模块日志配置
    """
    config = DEFAULT_LOG_CONFIG.copy()
    if module_name in MODULE_LOG_CONFIG:
        config.update(MODULE_LOG_CONFIG[module_name])
    return config

def get_log_level(level_str):
    """获取日志级别
    
    Args:
        level_str: 日志级别字符串 (DEBUG/INFO/WARNING/ERROR/CRITICAL)
    
    Returns:
        int: 日志级别
    """
    return LOG_LEVEL.get(level_str.upper(), logging.INFO)