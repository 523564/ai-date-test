#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
待办事项功能测试脚本
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from user_auth import UserAuth
from deepseek_api import DeepSeekAPI
import config

def test_todo_parse():
    """测试待办事项解析功能"""
    print("=== 测试待办事项解析功能 ===")
    
    try:
        api = DeepSeekAPI()
        
        # 测试用例
        test_cases = [
            "明天下午5点前完成项目报告",
            "记得买牛奶和鸡蛋",
            "下周需要整理工作文档，优先级低",
            "今天完成代码审查，截止到晚上10点"
        ]
        
        for case in test_cases:
            print(f"\n用户输入: {case}")
            todo_data = api.parse_todo(case)
            print(f"解析结果: {todo_data}")
            
        print("\n待办事项解析测试完成！")
        return True
    except Exception as e:
        print(f"待办事项解析测试失败: {e}")
        return False

def test_todo_save():
    """测试待办事项保存功能"""
    print("\n=== 测试待办事项保存功能 ===")
    
    try:
        auth = UserAuth()
        
        # 测试用户
        test_user = {"username": "test"}
        
        # 创建待办事项
        todo_data = {
            "title": "完成项目报告",
            "description": "需要包含市场分析和财务预测",
            "due_date": "明天下午5点",
            "priority": "high"
        }
        
        print(f"创建待办事项: {todo_data}")
        success, todo = auth.create_todo(test_user, todo_data)
        if success:
            print(f"创建成功: {todo}")
        else:
            print("创建失败")
            return False
        
        # 加载待办事项
        todos = auth.load_todos(test_user)
        print(f"加载待办事项: {todos}")
        
        # 标记待办事项为完成
        if todos:
            todo_id = todos[0]["id"]
            success = auth.complete_todo(test_user, todo_id)
            if success:
                print(f"标记待办事项 {todo_id} 为完成")
            else:
                print(f"标记待办事项 {todo_id} 为完成失败")
                return False
        
        # 加载待办事项，验证状态变化
        todos = auth.load_todos(test_user)
        print(f"加载待办事项（完成后）: {todos}")
        
        # 删除待办事项
        if todos:
            todo_id = todos[0]["id"]
            success = auth.delete_todo(test_user, todo_id)
            if success:
                print(f"删除待办事项 {todo_id}")
            else:
                print(f"删除待办事项 {todo_id} 失败")
                return False
        
        # 加载待办事项，验证删除
        todos = auth.load_todos(test_user)
        print(f"加载待办事项（删除后）: {todos}")
        
        print("\n待办事项保存测试完成！")
        return True
    except Exception as e:
        print(f"待办事项保存测试失败: {e}")
        return False

if __name__ == "__main__":
    print("待办事项功能测试开始...")
    
    parse_success = test_todo_parse()
    save_success = test_todo_save()
    
    if parse_success and save_success:
        print("\n所有测试通过！待办事项功能正常工作。")
    else:
        print("\n测试失败！待办事项功能存在问题。")
