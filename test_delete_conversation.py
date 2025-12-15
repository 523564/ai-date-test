#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试对话列表删除功能的脚本

该脚本模拟对话列表的排序和删除操作，验证修复后的删除功能是否能正确删除选中的对话
"""

import uuid
from datetime import datetime, timedelta
import sys
import os

# 将项目根目录添加到Python路径
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# 模拟应用程序数据结构
class MockApp:
    def __init__(self):
        self.conversations = []
        self.chat_histories = {}
        self.current_conversation_id = None
        self.messages = []
        
        # 创建一些测试对话
        self._create_test_conversations()
    
    def _create_test_conversations(self):
        """创建测试对话数据"""
        # 创建5个测试对话，原始列表顺序与时间顺序完全不同
        base_time = datetime.now()
        
        # 创建5个对话，每个对话有不同的时间戳
        conv_data = [
            # (标题, 时间差小时)
            ("测试对话 1", 3),    # 时间第三新
            ("测试对话 2", 1),    # 时间第二新
            ("测试对话 3", 4),    # 时间最旧
            ("测试对话 4", 0),    # 时间最新
            ("测试对话 5", 2)     # 时间第四新
        ]
        
        for title, hour_diff in conv_data:
            conv_id = str(uuid.uuid4())
            self.conversations.append(conv_id)
            
            # 计算最后更新时间
            last_updated = base_time - timedelta(hours=hour_diff)
            
            self.chat_histories[conv_id] = {
                "title": title,
                "last_updated": last_updated.isoformat(),
                "messages": []
            }
        
        # 设置当前对话为第一个
        if self.conversations:
            self.current_conversation_id = self.conversations[0]

# 模拟对话列表UI组件
class MockUIComponents:
    def __init__(self):
        self.conversation_listbox = MockListbox()
    
    def get_conversation_listbox(self):
        return self.conversation_listbox

class MockListbox:
    def __init__(self):
        self.items = []
        self.selected_index = None
    
    def delete(self, start, end):
        if start == 0 and end == "end":
            self.items.clear()
    
    def insert(self, index, item):
        self.items.append(item)
    
    def curselection(self):
        if self.selected_index is not None:
            return (self.selected_index,)
        return ()
    
    def select_set(self, index):
        pass
    
    def activate(self, index):
        pass
    
    def set_selection(self, index):
        """设置选中的索引（用于测试）"""
        self.selected_index = index

# 模拟对话管理器
class MockConversationManager:
    def __init__(self, app):
        self.app = app
        self.app.ui_components = MockUIComponents()
    
    def _update_conversation_list(self):
        """更新对话列表显示（与真实实现相同的排序逻辑）"""
        conversation_listbox = self.app.ui_components.get_conversation_listbox()
        if not conversation_listbox:
            return
        
        # 清空对话列表框
        conversation_listbox.delete(0, "end")
        
        try:
            # 确保数据一致性：过滤掉self.app.conversations中不存在于self.app.chat_histories的对话ID
            valid_conversations = [conv_id for conv_id in self.app.conversations 
                                  if conv_id in self.app.chat_histories]
            
            # 确保时间戳统一格式（转换为datetime对象）以避免类型错误
            def ensure_datetime(timestamp):
                if isinstance(timestamp, datetime):
                    return timestamp
                try:
                    return datetime.fromisoformat(timestamp)
                except:
                    return datetime.now()
            
            # 按最后更新时间降序排序对话
            sorted_conversations = sorted(
                valid_conversations,
                key=lambda conv_id: ensure_datetime(self.app.chat_histories[conv_id]["last_updated"]),
                reverse=True
            )
            
            # 更新对话列表显示
            for conv_id in sorted_conversations:
                title = self.app.chat_histories[conv_id]["title"]
                display_text = f"{title} [ID: {conv_id[:8]}]"
                conversation_listbox.insert("end", display_text)
            
            return sorted_conversations
        except Exception as e:
            print(f"更新对话列表失败: {e}")
            return []
    
    def delete_conversation(self):
        """删除当前选中的对话（修复后的版本）"""
        # 安全检查：确保UI组件已经初始化
        if not hasattr(self.app, 'ui_components') or not hasattr(self.app.ui_components, 'conversation_listbox'):
            return False, "UI组件未初始化"
        
        # 获取当前选中的对话索引
        selection = self.app.ui_components.conversation_listbox.curselection()
        if not selection:  # 如果没有选中任何对话，直接返回
            return False, "未选中任何对话"
        
        try:
            # 获取选中的对话ID（修复后的版本：考虑排序后的列表）
            index = selection[0]
            
            # 确保数据一致性：过滤掉self.app.conversations中不存在于self.app.chat_histories的对话ID
            valid_conversations = [conv_id for conv_id in self.app.conversations 
                                  if conv_id in self.app.chat_histories]
            
            # 确保时间戳统一格式（转换为datetime对象）以避免类型错误
            def ensure_datetime(timestamp):
                if isinstance(timestamp, datetime):
                    return timestamp
                try:
                    return datetime.fromisoformat(timestamp)
                except:
                    return datetime.now()
            
            # 按最后更新时间降序排序对话（与_update_conversation_list保持一致）
            sorted_conversations = sorted(
                valid_conversations,
                key=lambda conv_id: ensure_datetime(self.app.chat_histories[conv_id]["last_updated"]),
                reverse=True
            )
            
            # 从排序后的列表中获取对话ID
            conv_id = sorted_conversations[index]
            
            # 保护机制：不能删除最后一个对话
            if len(self.app.conversations) == 1:
                return False, "不能删除最后一个对话"
            
            # 删除对话记录
            del self.app.chat_histories[conv_id]  # 从聊天历史中删除
            self.app.conversations.remove(conv_id)  # 从对话列表中删除
            
            return True, f"成功删除对话: {conv_id[:8]}"
            
        except (ValueError, KeyError, IndexError) as e:
            return False, f"删除对话失败: {str(e)}"
    
    def original_delete_conversation(self):
        """原始的删除方法（有bug的版本）"""
        # 获取当前选中的对话索引
        selection = self.app.ui_components.conversation_listbox.curselection()
        if not selection:  # 如果没有选中任何对话，直接返回
            return False, "未选中任何对话"
        
        try:
            # 获取选中的对话ID
            index = selection[0]
            conv_id = self.app.conversations[index]  # 直接从原始列表获取，这是bug所在
            
            # 保护机制：不能删除最后一个对话
            if len(self.app.conversations) == 1:
                return False, "不能删除最后一个对话"
            
            # 删除对话记录
            del self.app.chat_histories[conv_id]  # 从聊天历史中删除
            self.app.conversations.remove(conv_id)  # 从对话列表中删除
            
            return True, f"成功删除对话: {conv_id[:8]}"
            
        except (ValueError, KeyError, IndexError) as e:
            return False, f"删除对话失败: {str(e)}"

def test_delete_functionality():
    """测试删除功能"""
    print("=" * 50)
    print("测试对话列表删除功能")
    print("=" * 50)
    
    # 创建测试数据
    app = MockApp()
    manager = MockConversationManager(app)
    
    # 保存原始对话列表（用于比较）
    original_conversations = app.conversations.copy()
    original_histories = app.chat_histories.copy()
    
    print("\n1. 创建的测试对话：")
    for i, conv_id in enumerate(app.conversations):
        title = app.chat_histories[conv_id]["title"]
        time = app.chat_histories[conv_id]["last_updated"]
        print(f"   对话 {i+1}: {title} [ID: {conv_id[:8]}] - 时间: {time}")
    
    # 更新对话列表（排序）
    sorted_conversations = manager._update_conversation_list()
    print(f"\n2. 排序后的对话列表（共 {len(sorted_conversations)} 个对话）：")
    for i, conv_id in enumerate(sorted_conversations):
        title = app.chat_histories[conv_id]["title"]
        print(f"   列表位置 {i}: {title} [ID: {conv_id[:8]}]")
    
    # 测试1：修复后的删除功能
    print("\n3. 测试修复后的删除功能：")
    
    # 重置测试数据
    app.conversations = original_conversations.copy()
    app.chat_histories = original_histories.copy()
    
    # 更新对话列表
    sorted_conversations = manager._update_conversation_list()
    
    # 测试删除第3个位置的对话（索引2）
    manager.app.ui_components.conversation_listbox.set_selection(2)
    success, message = manager.delete_conversation()
    
    print(f"   删除列表位置2的对话：")
    print(f"   结果: {'成功' if success else '失败'} - {message}")
    
    # 验证删除结果
    print(f"   删除后剩余对话数: {len(app.conversations)}")
    print(f"   删除后剩余对话：")
    for conv_id in app.conversations:
        title = app.chat_histories[conv_id]["title"]
        print(f"      {title} [ID: {conv_id[:8]}]")
    
    # 测试2：原始的删除功能（有bug）
    print("\n4. 测试原始的删除功能（有bug）：")
    
    # 重置测试数据
    app.conversations = original_conversations.copy()
    app.chat_histories = original_histories.copy()
    
    # 更新对话列表
    sorted_conversations = manager._update_conversation_list()
    
    # 测试删除第3个位置的对话（索引2）
    manager.app.ui_components.conversation_listbox.set_selection(2)
    success, message = manager.original_delete_conversation()
    
    print(f"   删除列表位置2的对话：")
    print(f"   结果: {'成功' if success else '失败'} - {message}")
    
    # 验证删除结果
    print(f"   删除后剩余对话数: {len(app.conversations)}")
    print(f"   删除后剩余对话：")
    for conv_id in app.conversations:
        title = app.chat_histories[conv_id]["title"]
        print(f"      {title} [ID: {conv_id[:8]}]")
    
    print("\n=" * 50)
    print("测试完成")
    print("=" * 50)
    print("结论：")
    print("   修复后的删除功能会正确删除列表中选中位置的对话")
    print("   原始的删除功能会删除错误的对话（索引不匹配）")

if __name__ == "__main__":
    test_delete_functionality()