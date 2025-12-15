import os
import sys
import json
import tkinter as tk

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from conversation.conversation_manager import ConversationManager

class MockApp:
    """模拟应用程序类，用于测试ConversationManager"""
    def __init__(self):
        self.root = tk.Tk()
        self.messages = []
        self.chat_histories = {}
        self.current_conversation_id = None
        self.conversations = []
        self.current_username = None
        
    def update_chat_display(self):
        """模拟更新聊天显示的方法"""
        pass
    
    def scroll_to_bottom(self):
        """模拟滚动到底部的方法"""
        pass

def test_chat_history():
    """测试聊天历史记录的保存和加载功能"""
    print("测试聊天历史记录功能...")
    
    # 创建模拟应用程序实例
    app = MockApp()
    
    # 创建对话管理器实例
    cm = ConversationManager(app)
    
    # 创建一个新对话
    cm.create_new_conversation()
    
    # 添加一些测试消息
    from datetime import datetime
    
    # 用户消息
    user_msg = {
        "role": "user",
        "content": "你好，这是一条测试消息",
        "timestamp": datetime.now().isoformat()
    }
    
    # 助手消息
    assistant_msg = {
        "role": "assistant",
        "content": "你好，这是AI的回复",
        "timestamp": datetime.now().isoformat()
    }
    
    # 将消息添加到当前对话
    if app.current_conversation_id:
        app.messages.append(user_msg)
        app.messages.append(assistant_msg)
        
        # 同时更新对话历史
        app.chat_histories[app.current_conversation_id]["messages"].append(user_msg.copy())
        app.chat_histories[app.current_conversation_id]["messages"].append(assistant_msg.copy())
        
        # 更新最后更新时间
        app.chat_histories[app.current_conversation_id]["last_updated"] = datetime.now().isoformat()
    
    # 保存聊天历史
    print("保存聊天历史...")
    cm._save_chat_history()
    
    # 检查历史文件是否存在
    history_file = "data/chat_history.json"
    if os.path.exists(history_file):
        print(f"聊天历史文件已创建: {history_file}")
        
        # 读取并显示文件内容
        with open(history_file, "r", encoding="utf-8") as f:
            content = json.load(f)
            print("\n聊天历史文件内容:")
            print(json.dumps(content, ensure_ascii=False, indent=2))
            
        # 验证JSON格式是否正确
        try:
            json.dumps(content)
            print("\nJSON格式验证成功：文件内容可以被正确序列化")
        except json.JSONDecodeError as e:
            print(f"\nJSON格式验证失败：{e}")
    else:
        print(f"错误：聊天历史文件 {history_file} 未创建")
    
    # 加载聊天历史
    print("\n加载聊天历史...")
    cm.load_chat_history()
    
    # 显示当前对话列表
    print("\n当前对话列表:")
    for conv_id, conv in app.chat_histories.items():
        print(f"对话ID: {conv_id}, 标题: {conv['title']}, 消息数: {len(conv['messages'])}")
    
    # 关闭模拟窗口
    app.root.destroy()

if __name__ == "__main__":
    test_chat_history()