#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
响应格式化工具

提供统一的API响应格式，确保所有API返回一致的结构。
"""

import datetime


def format_success_response(data=None, message="操作成功"):
    """格式化成功响应
    
    Args:
        data: 响应数据（可选）
        message: 响应消息（可选，默认"操作成功"）
        
    Returns:
        dict: 格式化后的成功响应
    """
    response = {
        "success": True,
        "message": message,
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    if data is not None:
        response["data"] = data
    
    return response


def format_error_response(error, message="操作失败", status_code=400):
    """格式化错误响应
    
    Args:
        error: 错误信息
        message: 响应消息（可选，默认"操作失败"）
        status_code: HTTP状态码（可选，默认400）
        
    Returns:
        tuple: 包含格式化错误响应和HTTP状态码的元组
    """
    response = {
        "success": False,
        "message": message,
        "error": str(error),
        "timestamp": datetime.datetime.now().isoformat()
    }
    
    return response, status_code
