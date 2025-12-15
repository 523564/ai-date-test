import tkinter as tk
import customtkinter as ctk
from datetime import datetime
import uuid

# 测试消息气泡显示功能
class TestChatUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("测试聊天UI")
        self.root.geometry("800x600")
        
        # 设置主题
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("dark-blue")
        
        # 创建聊天区域
        self.chat_scrollable_frame = ctk.CTkScrollableFrame(self.root, fg_color="#1e1e1e")
        self.chat_scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 测试数据
        self.test_messages = [
            {
                "role": "assistant",
                "content": "你好！我是DeepSeek AI助手，有什么可以帮助你的吗？",
                "timestamp": datetime.now().isoformat()
            },
            {
                "role": "user",
                "content": "你好，测试一下消息显示",
                "timestamp": datetime.now().isoformat()
            },
            {
                "role": "assistant",
                "content": "测试消息显示正常！",
                "timestamp": datetime.now().isoformat()
            }
        ]
        
        # 显示测试消息
        for msg in self.test_messages:
            self._display_message(msg)
    
    def _display_message(self, msg):
        """显示单条消息"""
        if msg["role"] == "user":
            # 用户消息气泡（右对齐）
            msg_frame = ctk.CTkFrame(self.chat_scrollable_frame, fg_color="#1e1e1e")
            msg_frame.pack(fill="x", padx=10, pady=5, anchor="e")
            
            # 时间戳处理
            timestamp = msg["timestamp"]
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)
            
            # 时间戳
            timestamp_label = ctk.CTkLabel(
                msg_frame,
                text=timestamp.strftime("%H:%M"),
                font=ctk.CTkFont(size=10),
                text_color="#999999"
            )
            timestamp_label.pack(side="right", padx=(0, 10), pady=(0, 2))
            
            # 用户名
            user_label = ctk.CTkLabel(
                msg_frame,
                text="我",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#66b3ff"
            )
            user_label.pack(side="right", padx=(5, 10), anchor="ne")
            
            # 消息内容气泡
            bubble_frame = ctk.CTkFrame(
                msg_frame, 
                fg_color="#0078d4",
                corner_radius=18,
                width=400
            )
            bubble_frame.pack(side="right", padx=10, pady=5, fill="x", expand=False, anchor="ne")
            
            content_label = ctk.CTkLabel(
                bubble_frame,
                text=msg["content"],
                font=ctk.CTkFont(family="Microsoft YaHei UI", size=14),
                text_color="#ffffff",
                wraplength=450,
                justify="left"
            )
            content_label.pack(padx=20, pady=12, anchor="ne")
        else:
            # 助手消息气泡（左对齐）
            msg_frame = ctk.CTkFrame(self.chat_scrollable_frame, fg_color="#1e1e1e")
            msg_frame.pack(fill="x", padx=10, pady=5, anchor="w")
            
            # 时间戳处理
            timestamp = msg["timestamp"]
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)
            
            # 时间戳
            timestamp_label = ctk.CTkLabel(
                msg_frame,
                text=timestamp.strftime("%H:%M"),
                font=ctk.CTkFont(size=10),
                text_color="#999999"
            )
            timestamp_label.pack(side="left", padx=(10, 0), pady=(0, 2))
            
            # 助手名
            assistant_label = ctk.CTkLabel(
                msg_frame,
                text="DeepSeek",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#4ec9b0"
            )
            assistant_label.pack(side="left", padx=(10, 5), anchor="nw")
            
            # 消息内容气泡
            bubble_frame = ctk.CTkFrame(
                msg_frame, 
                fg_color="#333333",
                corner_radius=18,
                width=400
            )
            bubble_frame.pack(side="left", padx=10, pady=5, fill="x", expand=False, anchor="nw")
            
            content = msg["content"] if not msg.get("thinking") else "思考中..."
            content_label = ctk.CTkLabel(
                bubble_frame,
                text=content,
                font=ctk.CTkFont(family="Microsoft YaHei UI", size=14),
                text_color="#ffffff",
                wraplength=450,
                justify="left"
            )
            content_label.pack(padx=20, pady=12, anchor="nw")
    
    def run(self):
        self.root.mainloop()

# 运行测试
if __name__ == "__main__":
    test_ui = TestChatUI()
    test_ui.run()