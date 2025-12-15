#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本：验证对话切换时AI回复的正确归属
"""

import sys
import os
import threading
import time

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 模拟应用程序的核心组件
class MockApp:
    def __init__(self):
        self.current_conversation_id = "conv_1"
        self.current_session_id = "session_1"
        self.chat_histories = {
            "conv_1": {
                "title": "对话1",
                "messages": [],
                "last_updated": "2024-01-01T00:00:00"
            },
            "conv_2": {
                "title": "对话2",
                "messages": [],
                "last_updated": "2024-01-01T00:00:00"
            }
        }
        self.messages = []
    
    def save_chat_history(self):
        """模拟保存聊天历史"""
        print(f"保存聊天历史...")

class MockAPI:
    def __init__(self):
        pass
    
    def parse_schedule(self, message):
        return None
    
    def parse_todo(self, message):
        return None
    
    def call_api(self, conversation):
        """模拟API调用，延迟2秒返回结果"""
        time.sleep(2)
        return "这是AI的回复"

# 导入修复后的ChatManager类
from chat.chat_manager import ChatManager

# 创建模拟应用
app = MockApp()
app.api = MockAPI()
app.auth = None
app.root = None  # 不需要实际的UI组件

# 创建聊天管理器
chat_manager = ChatManager(app)
chat_manager.messages = app.messages
chat_manager.current_conversation_id = app.current_conversation_id
chat_manager.chat_histories = app.chat_histories

# 测试函数：模拟用户发送消息并切换对话
def test_conversation_switch():
    print("=== 测试对话切换时AI回复的归属 ===")
    
    # 模拟用户在对话1中发送消息
    print("1. 用户在对话1中发送消息：'你好'")
    message = "你好"
    
    # 模拟send_message方法的核心逻辑
    user_message = {
        "role": "user",
        "content": message,
        "timestamp": "2024-01-01T00:00:00"
    }
    chat_manager.messages.append(user_message)
    
    # 更新对话1的历史
    if chat_manager.current_conversation_id:
        chat_manager.chat_histories[chat_manager.current_conversation_id]["messages"].append(user_message)
    
    # 启动AI回复线程
    current_conv_id = chat_manager.current_conversation_id
    threading.Thread(target=chat_manager._get_ai_response, args=(message, current_conv_id), daemon=True).start()
    
    # 等待0.5秒，然后切换到对话2
    print("2. 等待0.5秒，然后切换到对话2")
    time.sleep(0.5)
    
    # 模拟切换到对话2
    print(f"3. 切换到对话2")
    app.current_conversation_id = "conv_2"
    chat_manager.current_conversation_id = "conv_2"
    
    # 清空当前消息列表并加载对话2的消息
    chat_manager.messages.clear()
    chat_manager.messages.extend(app.chat_histories["conv_2"]["messages"])
    
    # 等待AI回复完成
    print("4. 等待AI回复完成")
    time.sleep(3)
    
    # 显示测试结果
    print("\n=== 测试结果 ===")
    print(f"对话1的消息: {[msg['role'] + ': ' + msg['content'] for msg in app.chat_histories['conv_1']['messages']]}")
    print(f"对话2的消息: {[msg['role'] + ': ' + msg['content'] for msg in app.chat_histories['conv_2']['messages']]}")
    print(f"当前消息列表(对话2): {[msg['role'] + ': ' + msg['content'] for msg in chat_manager.messages]}")
    
    # 验证修复是否有效
    conv1_has_response = any(msg['role'] == 'assistant' and msg['content'] for msg in app.chat_histories['conv_1']['messages'])
    conv2_has_response = any(msg['role'] == 'assistant' and msg['content'] for msg in app.chat_histories['conv_2']['messages'])
    
    print("\n=== 验证结果 ===")
    if conv1_has_response and not conv2_has_response:
        print("✅ 修复成功！AI回复正确地添加到了对话1中")
        return True
    else:
        print("❌ 修复失败！AI回复被错误地添加到了其他对话中")
        return False

if __name__ == "__main__":
    success = test_conversation_switch()
    sys.exit(0 if success else 1)
