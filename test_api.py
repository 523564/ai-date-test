#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API测试脚本

测试服务器的API端点是否正常工作。
"""

import requests

# 服务器地址
BASE_URL = "http://localhost:5000/api"

def test_register():
    """测试用户注册"""
    print("测试用户注册...")
    
    # 测试数据
    user_data = {
        "username": "testuser",
        "password": "testpassword",
        "email": "test@example.com"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=user_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response
    except Exception as e:
        print(f"错误: {e}")
        return None

def test_login():
    """测试用户登录"""
    print("\n测试用户登录...")
    
    # 测试数据
    login_data = {
        "username": "testuser",
        "password": "testpassword"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/login", json=login_data)
        print(f"状态码: {response.status_code}")
        print(f"响应: {response.json()}")
        return response
    except Exception as e:
        print(f"错误: {e}")
        return None

if __name__ == "__main__":
    # 测试注册
    register_response = test_register()
    
    # 如果注册成功，测试登录
    if register_response and register_response.status_code == 201:
        test_login()
