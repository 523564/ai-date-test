import tkinter as tk
import customtkinter as ctk
import datetime
import uuid
import os
import json

# 设置DPI
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except:
    pass

# 设置customtkinter主题
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SimpleChatUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.geometry("1050x600")
        self.root.minsize(900, 400)
        self.root.configure(bg="#1e1e1e")
        
        # 初始化聊天历史
        self.messages = []
        self.chat_histories = {}
        self.current_conversation_id = None
        self.conversations = []
        
        # 初始化UI
        self._init_ui()
        
        # 绑定事件
        self._bind_events()
        
    def _init_ui(self):
        """初始化UI组件"""
        # 创建主容器
        self.main_frame = ctk.CTkFrame(self.root, fg_color="#1e1e1e")
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 左侧对话列表区域
        self.conversation_frame = ctk.CTkFrame(self.main_frame, fg_color="#252525", corner_radius=10)
        self.conversation_frame.pack(side="left", fill="y", padx=5, pady=0, ipady=5)
        
        # 对话列表标题
        self.conversation_title = ctk.CTkLabel(
            self.conversation_frame, 
            text="对话历史", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=16, weight="bold"),
            text_color="#ffffff"
        )
        self.conversation_title.pack(fill="x", pady=(10, 5), padx=10)
        
        # 新建对话按钮
        self.new_conversation_btn = ctk.CTkButton(
            self.conversation_frame,
            text="新建对话",
            command=self._create_new_conversation,
            corner_radius=8,
            fg_color="#0078d4",
            hover_color="#106ebe",
            width=230,
            height=35
        )
        self.new_conversation_btn.pack(pady=5, padx=10)
        
        # 对话列表
        self.conversation_listbox = ctk.CTkListbox(
            self.conversation_frame,
            fg_color="#1e1e1e",
            text_color="#ffffff",
            border_width=0,
            highlight_thickness=0,
            select_color="#3a3a3a",
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=12),
            width=230
        )
        self.conversation_listbox.pack(fill="both", expand=True, padx=10, pady=5)
        self.conversation_listbox.bind("<<ListboxSelect>>", self._on_conversation_select)
        
        # 删除对话按钮
        self.delete_conversation_btn = ctk.CTkButton(
            self.conversation_frame,
            text="删除对话",
            command=self._delete_conversation,
            corner_radius=8,
            fg_color="#d13438",
            hover_color="#b32d30",
            width=230,
            height=35
        )
        self.delete_conversation_btn.pack(pady=5, padx=10)
        
        # 右侧聊天区域
        self.chat_area = ctk.CTkFrame(self.main_frame, fg_color="#1e1e1e")
        self.chat_area.pack(side="right", fill="both", expand=True, padx=(0, 5))
        
        # 顶部标题栏
        self.header_frame = ctk.CTkFrame(self.chat_area, fg_color="#252525", corner_radius=10)
        self.header_frame.pack(fill="x", pady=(0, 10), padx=5)
        
        # 标题
        self.title_label = ctk.CTkLabel(
            self.header_frame, 
            text="DeepSeek AI Assistant", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=20, weight="bold"),
            text_color="#ffffff"
        )
        self.title_label.pack(side="left", padx=20, pady=15)
        
        # 3. 底部输入区域
        self.input_frame = ctk.CTkFrame(self.chat_area, fg_color="#252525", corner_radius=10)
        self.input_frame.pack(fill="x", padx=5, pady=(0, 5))
        self.input_frame.columnconfigure(0, weight=1)
        self.input_frame.columnconfigure(1, minsize=80)
        self.input_frame.columnconfigure(2, minsize=60)
        self.input_frame.rowconfigure(0, weight=1)
        
        # 输入框
        self.user_input = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="输入您的问题...",
            height=40,
            corner_radius=20,
            fg_color="#333333",
            text_color="#ffffff",
            placeholder_text_color="#999999"
        )
        self.user_input.grid(row=0, column=0, padx=15, pady=15, sticky="ew")
        
        # 清空按钮
        self.clear_btn = ctk.CTkButton(
            self.input_frame,
            text="清空",
            width=60,
            height=40,
            corner_radius=20,
            fg_color="#555555",
            hover_color="#666666"
        )
        self.clear_btn.grid(row=0, column=1, padx=(0, 5), pady=15, sticky="ew")
        
        # 发送按钮
        self.send_btn = ctk.CTkButton(
            self.input_frame,
            text="发送",
            width=80,
            height=40,
            corner_radius=20,
            fg_color="#0078d4",
            hover_color="#106ebe"
        )
        self.send_btn.grid(row=0, column=2, padx=15, pady=15, sticky="ew")
        
        # 创建新对话
        self._create_new_conversation()
    
    def _bind_events(self):
        """绑定事件"""
        self.send_btn.configure(command=self.send_message)
        self.user_input.bind("<Return>", lambda e: self.send_message())
        self.clear_btn.configure(command=self.clear_chat)
    
    def _create_new_conversation(self):
        """创建新对话"""
        conv_id = str(uuid.uuid4())
        self.current_conversation_id = conv_id
        self.messages = []
        self.chat_histories[conv_id] = {
            "title": "新对话",
            "last_updated": datetime.datetime.now().isoformat(),
            "messages": []
        }
        self.conversations.append(conv_id)
        self._update_conversation_list()
        self.update_chat_display()
    
    def _on_conversation_select(self, event):
        """选择对话时的处理"""
        selection = self.conversation_listbox.curselection()
        if selection:
            index = selection[0]
            conv_id = self.conversations[index]
            self._switch_conversation(conv_id)
    
    def _switch_conversation(self, conv_id):
        """切换到指定对话"""
        self.current_conversation_id = conv_id
        self.messages = self.chat_histories[conv_id]["messages"].copy()
        self.update_chat_display()
    
    def _update_conversation_list(self):
        """更新对话列表显示"""
        if hasattr(self, 'conversation_listbox'):
            self.conversation_listbox.delete(0, tk.END)
            
            for conv_id in self.conversations:
                conv = self.chat_histories[conv_id]
                self.conversation_listbox.insert(tk.END, conv["title"])
    
    def _delete_conversation(self):
        """删除当前对话"""
        if len(self.conversations) == 1:
            return
        
        conv_id = self.current_conversation_id
        del self.chat_histories[conv_id]
        self.conversations.remove(conv_id)
        
        self._switch_conversation(self.conversations[0])
        self._update_conversation_list()
    
    def send_message(self):
        """发送消息"""
        message = self.user_input.get().strip()
        if not message:
            return
        
        # 清空输入框
        self.user_input.delete(0, tk.END)
        
        # 添加用户消息
        user_message = {
            "role": "user",
            "content": message,
            "timestamp": datetime.datetime.now().isoformat()
        }
        self.messages.append(user_message)
        
        # 更新当前对话
        if self.current_conversation_id:
            self.chat_histories[self.current_conversation_id]["messages"].append(user_message)
            self.chat_histories[self.current_conversation_id]["title"] = message[:50] if len(message) > 50 else message
            self.chat_histories[self.current_conversation_id]["last_updated"] = datetime.datetime.now().isoformat()
        
        self._update_conversation_list()
        self.update_chat_display()
    
    def update_chat_display(self):
        """更新聊天显示"""
        # 清空聊天区域
        for widget in self.root.winfo_children():
            if isinstance(widget, ctk.CTkFrame) and widget != self.main_frame:
                widget.destroy()
    
    def clear_chat(self):
        """清空聊天"""
        self.messages = []
        if self.current_conversation_id:
            self.chat_histories[self.current_conversation_id]["messages"] = []
        self.update_chat_display()
    
    def run(self):
        """运行UI主循环"""
        self.root.mainloop()

if __name__ == "__main__":
    app = SimpleChatUI()
    app.run()