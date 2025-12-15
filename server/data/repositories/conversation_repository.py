#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话仓储类

负责对话数据的访问逻辑，作为服务层和存储层之间的中间层。
"""

import uuid
import datetime


class ConversationRepository:
    """对话仓储类
    
    提供对话数据的CRUD操作，依赖于ConversationStorage实例。
    """
    
    def __init__(self, storage):
        """初始化对话仓储
        
        Args:
            storage: ConversationStorage实例
        """
        self.storage = storage
    
    def get_all_conversations(self):
        """获取所有对话
        
        Returns:
            list: 对话列表
        """
        return self.storage.get_all_conversations()
    
    def get_conversation_by_id(self, conversation_id):
        """根据ID获取对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            dict: 对话信息，或None如果不存在
        """
        return self.storage.get_conversation(conversation_id)
    
    def create_conversation(self, title, user_id, initial_message=None):
        """创建新对话
        
        Args:
            title: 对话标题
            user_id: 用户ID
            initial_message: 初始消息（可选）
            
        Returns:
            dict: 创建的对话信息
        """
        conversation_id = str(uuid.uuid4())
        now = datetime.datetime.now().isoformat()
        
        conversation = {
            "conversation_id": conversation_id,
            "title": title,
            "user_id": user_id,
            "created_at": now,
            "updated_at": now,
            "messages": []
        }
        
        if initial_message:
            conversation["messages"].append({
                "message_id": str(uuid.uuid4()),
                "sender": "user",
                "content": initial_message,
                "timestamp": now
            })
        
        self.storage.save_conversation(conversation)
        return conversation
    
    def add_message(self, conversation_id, user_id, content, sender="user"):
        """向对话添加消息
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID
            content: 消息内容
            sender: 发送者（user或assistant）
            
        Returns:
            dict: 更新后的对话信息，或None如果对话不存在
        """
        conversation = self.get_conversation_by_id(conversation_id)
        if not conversation:
            return None
        
        message = {
            "message_id": str(uuid.uuid4()),
            "sender": sender,
            "content": content,
            "timestamp": datetime.datetime.now().isoformat()
        }
        
        return self.storage.add_message(conversation_id, message)
    
    def update_conversation_title(self, conversation_id, title):
        """更新对话标题
        
        Args:
            conversation_id: 对话ID
            title: 新标题
            
        Returns:
            dict: 更新后的对话信息，或None如果对话不存在
        """
        conversation = self.get_conversation_by_id(conversation_id)
        if not conversation:
            return None
        
        conversation["title"] = title
        conversation["updated_at"] = datetime.datetime.now().isoformat()
        
        self.storage.save_conversation(conversation)
        return conversation
    
    def delete_conversation(self, conversation_id):
        """删除对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            bool: 删除是否成功
        """
        return self.storage.delete_conversation(conversation_id)
    
    def get_user_conversations(self, user_id):
        """获取用户的所有对话
        
        Args:
            user_id: 用户ID
            
        Returns:
            list: 用户的对话列表
        """
        all_conversations = self.get_all_conversations()
        return [conv for conv in all_conversations if conv.get("user_id") == user_id]
