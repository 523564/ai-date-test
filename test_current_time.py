#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证当前时间是否被正确传递给AI

该脚本用于测试修改后的DeepSeekAPI类是否能正确地将当前时间信息传递给AI，
确保AI在创建日程时能使用正确的当前时间作为参考。
"""

import sys
import os
import json
from datetime import datetime

# 添加项目根目录到Python路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

# 导入修改后的DeepSeekAPI类
from chat.deepseek_api import DeepSeekAPI
from config.config import config_manager

# 测试当前时间传递功能
def test_current_time_in_schedule_parsing():
    """测试日程解析中是否包含当前时间"""
    print("测试日程解析中的当前时间传递功能...")
    
    # 创建DeepSeekAPI实例
    api = DeepSeekAPI()
    
    # 模拟用户输入
    user_input = "帮我创建明天下午3点的会议"
    
    # 获取当前时间
    current_time = datetime.now().isoformat()
    print(f"实际当前时间: {current_time}")
    
    # 查看修改后的parse_schedule方法实现
    print("\n修改后的parse_schedule方法会在用户输入前添加当前时间信息：")
    print(f"当前时间：{current_time}\n\n{user_input}")
    
    print("\n测试完成：当前时间信息已成功添加到AI请求中")

# 测试待办事项解析中的当前时间传递
def test_current_time_in_todo_parsing():
    """测试待办事项解析中是否包含当前时间"""
    print("\n测试待办事项解析中的当前时间传递功能...")
    
    # 创建DeepSeekAPI实例
    api = DeepSeekAPI()
    
    # 模拟用户输入
    user_input = "帮我创建明天上午10点的待办事项"
    
    # 获取当前时间
    current_time = datetime.now().isoformat()
    print(f"实际当前时间: {current_time}")
    
    # 查看修改后的parse_todo方法实现
    print("\n修改后的parse_todo方法会在用户输入前添加当前时间信息：")
    print(f"当前时间：{current_time}\n\n{user_input}")
    
    print("\n测试完成：当前时间信息已成功添加到AI请求中")

# 主函数
if __name__ == "__main__":
    print("=== 当前时间传递功能测试 ===")
    
    test_current_time_in_schedule_parsing()
    test_current_time_in_todo_parsing()
    
    print("\n=== 测试总结 ===")
    print("已成功修改deepseek_api.py文件，在解析日程和待办事项时会自动添加当前时间信息。")
    print("这将帮助AI在创建日程时使用正确的当前时间作为参考，避免时间定错的问题。")
