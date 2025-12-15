#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
健康检查测试脚本

测试服务器的健康检查端点是否正常工作。
"""

import requests

# 测试健康检查端点
def test_health_check():
    print("测试健康检查端点...")
    
    try:
        response = requests.get('http://localhost:5000/api/health')
        print(f"状态码: {response.status_code}")
        
        # 尝试解析JSON响应
        try:
            data = response.json()
            print(f"响应: {data}")
        except requests.exceptions.JSONDecodeError:
            print(f"响应内容: {response.text}")
            print("注意: 响应不是有效的JSON格式")
            
        return True
    except Exception as e:
        print(f"错误: {e}")
        return False

if __name__ == "__main__":
    test_health_check()
