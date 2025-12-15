import tkinter as tk
import customtkinter as ctk

class TestUI:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.geometry("900x600")
        self.root.title("测试程序")
        self.root.withdraw()  # 隐藏主窗口
        
        # 创建登录窗口
        self._show_login_window()
        
    def _show_login_window(self):
        """显示登录窗口"""
        self.login_window = ctk.CTkToplevel(self.root)
        self.login_window.title("登录")
        self.login_window.geometry("300x200")
        self.login_window.resizable(False, False)
        self.login_window.grab_set()
        
        # 用户名
        ctk.CTkLabel(self.login_window, text="用户名:").pack(pady=5)
        self.username_entry = ctk.CTkEntry(self.login_window)
        self.username_entry.pack(pady=5)
        
        # 密码
        ctk.CTkLabel(self.login_window, text="密码:").pack(pady=5)
        self.password_entry = ctk.CTkEntry(self.login_window, show="*")
        self.password_entry.pack(pady=5)
        
        # 登录按钮
        ctk.CTkButton(self.login_window, text="登录", command=self._handle_login).pack(pady=10)
        
    def _handle_login(self):
        """处理登录"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if username and password:
            # 关闭登录窗口
            self.login_window.destroy()
            
            # 初始化UI
            self._init_ui()
            
            # 显示主窗口
            self.root.deiconify()
    
    def _init_ui(self):
        """初始化UI"""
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
        
        # 右侧聊天区域
        self.chat_area = ctk.CTkFrame(self.main_frame, fg_color="#1e1e1e")
        self.chat_area.pack(side="right", fill="both", expand=True, padx=(0, 5))
        
        # 标题
        self.title_label = ctk.CTkLabel(
            self.chat_area, 
            text="DeepSeek AI Assistant", 
            font=ctk.CTkFont(family="Microsoft YaHei UI", size=20, weight="bold"),
            text_color="#ffffff"
        )
        self.title_label.pack(side="top", padx=20, pady=15)
        
    def run(self):
        """运行程序"""
        self.root.mainloop()

if __name__ == "__main__":
    app = TestUI()
    app.run()