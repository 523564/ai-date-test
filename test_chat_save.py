#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试聊天历史保存功能

该脚本模拟用户发送消息并验证聊天历史是否自动保存。
"""

import sys
import os
import json
import tempfile
import shutil
import time

# 添加项目根目录到路径
sys.path.append(os.path.abspath('.'))

from ui.chat_ui import DeepSeekChatUI
from chat.deepseek_api import DeepSeekAPI
import customtkinter as ctk

class TestApp:
    """测试应用程序类"""
    def __init__(self):
        # 创建临时目录用于测试
        self.temp_dir = tempfile.mkdtemp()
        print(f"创建临时目录: {self.temp_dir}")
        
        # 创建CTk主窗口
        self.root = ctk.CTk()
        self.root.title("测试聊天保存功能")
        self.root.geometry("400x300")
        
        # 初始化API
        self.api = DeepSeekAPI()
        
        # 初始化聊天UI
        self.chat_ui = DeepSeekChatUI(self.root, self.api)
        
        # 替换数据目录为临时目录
        self.chat_ui.conversation_manager.data_dir = os.path.join(self.temp_dir, "data")
        
        # 创建测试按钮
        self.test_button = ctk.CTkButton(self.root, text="运行测试", command=self.run_test)
        self.test_button.pack(pady=20)
        
        # 创建结果标签
        self.result_label = ctk.CTkLabel(self.root, text="")
        self.result_label.pack(pady=10)
        
        # 初始化测试数据
        self._init_test_data()
    
    def _init_test_data(self):
        """初始化测试数据"""
        # 创建新对话
        self.chat_ui.conversation_manager._create_new_conversation()
        
        # 模拟登录状态
        self.chat_ui.auth.current_user = {
            "username": "test_user",
            "id": "test_user_id"
        }
        
        # 设置当前会话ID
        self.chat_ui.current_session_id = "test_session_id"
    
    def run_test(self):
        """运行测试"""
        try:
            # 模拟用户发送消息
            test_message = "这是一条测试消息"
            
            # 添加用户消息
            user_msg = {
                "role": "user",
                "content": test_message,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.%f")
            }
            
            # 添加到消息列表
            self.chat_ui.messages.append(user_msg)
            
            # 更新对话历史
            if self.chat_ui.current_conversation_id:
                self.chat_ui.chat_histories[self.chat_ui.current_conversation_id]["messages"].append(user_msg)
            
            # 模拟AI回复
            ai_response = "这是AI的回复"
            
            assistant_msg = {
                "role": "assistant",
                "content": ai_response,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.%f")
            }
            
            # 添加到消息列表
            self.chat_ui.messages.append(assistant_msg)
            
            # 更新对话历史
            if self.chat_ui.current_conversation_id:
                self.chat_ui.chat_histories[self.chat_ui.current_conversation_id]["messages"].append(assistant_msg)
                self.chat_ui.chat_histories[self.chat_ui.current_conversation_id]["last_updated"] = time.strftime("%Y-%m-%dT%H:%M:%S.%f")
            
            # 保存聊天历史
            self.chat_ui.save_chat_history()
            
            # 检查聊天历史文件是否创建
            chat_history_path = os.path.join(self.chat_ui.conversation_manager.data_dir, "chat_history.json")
            if os.path.exists(chat_history_path):
                # 读取聊天历史文件
                with open(chat_history_path, "r", encoding="utf-8") as f:
                    chat_history = json.load(f)
                
                # 验证聊天历史内容
                if (len(chat_history.get("conversations", [])) > 0 and 
                    len(chat_history["conversations"][0].get("messages", [])) == 2):
                    self.result_label.configure(text="测试通过：聊天历史已成功保存！", text_color="green")
                    print("测试通过：聊天历史已成功保存！")
                    print(f"聊天历史文件路径：{chat_history_path}")
                    print("聊天历史内容：")
                    print(json.dumps(chat_history, ensure_ascii=False, indent=2))
                else:
                    self.result_label.configure(text="测试失败：聊天历史内容不正确！", text_color="red")
                    print("测试失败：聊天历史内容不正确！")
            else:
                self.result_label.configure(text="测试失败：聊天历史文件未创建！", text_color="red")
                print("测试失败：聊天历史文件未创建！")
        
        except Exception as e:
            self.result_label.configure(text=f"测试失败：{str(e)}", text_color="red")
            print(f"测试失败：{str(e)}")
            import traceback
            traceback.print_exc()
    
    def run(self):
        """运行应用程序"""
        self.root.mainloop()
        
        # 清理临时目录
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            print(f"清理临时目录: {self.temp_dir}")

if __name__ == "__main__":
    app = TestApp()
    app.run()
