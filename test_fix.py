#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试脚本：验证日程和待办事项创建功能
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from auth.user_auth import UserAuth
from chat.deepseek_api import DeepSeekAPI
from logger.logger_manager import LoggerManager
import config
import tkinter as tk

# 创建一个简单的模拟App类用于LoggerManager
class MockApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()  # 隐藏主窗口

# 测试用户登录
def test_login(logger_manager):
    print("=== 测试用户登录功能 ===")
    
    try:
        auth = UserAuth(logger_manager)
        
        # 先注册一个测试用户
        register_success = auth.register("test_user", "password123")
        if register_success:
            print("注册测试用户成功")
        else:
            print("注册测试用户失败，可能已存在")
        
        # 登录
        session_id = auth.login("test_user", "password123")
        if session_id:
            print(f"登录成功，会话ID：{session_id}")
            return session_id
        else:
            print("登录失败")
            return None
    except Exception as e:
        print(f"登录测试失败: {e}")
        return None

# 测试日程创建
def test_schedule_creation(session_id, logger_manager):
    print("\n=== 测试日程创建功能 ===")
    
    try:
        auth = UserAuth(logger_manager)
        api = DeepSeekAPI()
        
        # 测试日程解析
        test_schedule = "明天下午3点参加团队会议"
        print(f"测试输入: {test_schedule}")
        
        # 先测试API调用是否正常
        test_response = api.call_api([{"role": "user", "content": "你好"}])
        print(f"API测试响应: {test_response}")
        
        schedule_data = api.parse_schedule(test_schedule)
        print(f"解析结果: {schedule_data}")
        
        # 创建日程
        if schedule_data and "title" in schedule_data:
            success, schedule = auth.create_schedule(session_id, schedule_data)
            if success:
                print(f"创建日程成功: {schedule}")
                return True
            else:
                print("创建日程失败")
                return False
        else:
            print("解析日程失败")
            return False
    except Exception as e:
        print(f"日程创建测试失败: {e}")
        return False

# 测试待办事项创建
def test_todo_creation(session_id, logger_manager):
    print("\n=== 测试待办事项创建功能 ===")
    
    try:
        auth = UserAuth(logger_manager)
        api = DeepSeekAPI()
        
        # 测试待办事项解析
        test_todo = "今天完成项目报告"
        print(f"测试输入: {test_todo}")
        
        todo_data = api.parse_todo(test_todo)
        print(f"解析结果: {todo_data}")
        
        # 创建待办事项
        if todo_data and "title" in todo_data:
            success, todo = auth.create_todo(session_id, todo_data)
            if success:
                print(f"创建待办事项成功: {todo}")
                return True
            else:
                print("创建待办事项失败")
                return False
        else:
            print("解析待办事项失败")
            return False
    except Exception as e:
        print(f"待办事项创建测试失败: {e}")
        return False

# 测试加载创建的日程和待办事项
def test_load_data(session_id, logger_manager):
    print("\n=== 测试加载创建的数据 ===")
    
    try:
        auth = UserAuth(logger_manager)
        
        # 加载日程
        schedules = auth.load_schedules(session_id)
        print(f"加载的日程数量: {len(schedules)}")
        for i, schedule in enumerate(schedules):
            print(f"日程 {i+1}: {schedule['title']} - {schedule['start_time']}")
        
        # 加载待办事项
        todos = auth.load_todos(session_id)
        print(f"\n加载的待办事项数量: {len(todos)}")
        for i, todo in enumerate(todos):
            print(f"待办事项 {i+1}: {todo['title']} - {todo['status']}")
        
        return True
    except Exception as e:
        print(f"数据加载测试失败: {e}")
        return False

# 主测试函数
def main():
    print("开始测试日程和待办事项创建功能...")
    
    # 创建模拟App和LoggerManager实例
    mock_app = MockApp()
    logger_manager = LoggerManager(mock_app)
    
    # 测试登录
    session_id = test_login(logger_manager)
    if not session_id:
        print("测试失败：无法登录")
        mock_app.root.destroy()
        return False
    
    # 测试日程创建
    schedule_success = test_schedule_creation(session_id, logger_manager)
    
    # 测试待办事项创建
    todo_success = test_todo_creation(session_id, logger_manager)
    
    # 测试加载数据
    load_success = test_load_data(session_id, logger_manager)
    
    # 总结测试结果
    print("\n=== 测试总结 ===")
    print(f"登录测试: {'通过' if session_id else '失败'}")
    print(f"日程创建测试: {'通过' if schedule_success else '失败'}")
    print(f"待办事项创建测试: {'通过' if todo_success else '失败'}")
    print(f"数据加载测试: {'通过' if load_success else '失败'}")
    
    all_passed = session_id and schedule_success and todo_success and load_success
    print(f"\n整体测试结果: {'全部通过' if all_passed else '部分失败'}")
    
    # 销毁模拟App窗口
    mock_app.root.destroy()
    
    return all_passed

if __name__ == "__main__":
    main()