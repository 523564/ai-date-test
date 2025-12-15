#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话数据模型

定义对话的数据结构和操作方法。
"""

from .base_model import BaseModel
from datetime import datetime

class ConversationModel(BaseModel):
    """对话数据模型"""
    
    def __init__(self, title, user_id=None, messages=None):
        super().__init__()
        self.title = title  # 对话标题
        self.user_id = user_id  # 所属用户ID
        self.messages = messages or []  # 对话消息列表
    
    def to_dict(self):
        """将模型转换为字典格式"""
        data = super().to_dict()
        data.update({
            'title': self.title,
            'user_id': self.user_id,
            'messages': [msg.to_dict() if hasattr(msg, 'to_dict') else msg for msg in self.messages]
        })
        return data
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建模型实例"""
        from .message_model import MessageModel
        
        instance = cls(
            title=data.get('title', '新对话'),
            user_id=data.get('user_id'),
            messages=[]
        )
        
        # 解析消息列表
        messages_data = data.get('messages', [])
        for msg_data in messages_data:
            instance.messages.append(MessageModel.from_dict(msg_data))
        
        # 使用父类方法设置公共属性
        instance.id = data.get('id', instance.id)
        instance.created_at = data.get('created_at', instance.created_at)
        instance.updated_at = data.get('updated_at', instance.updated_at)
        return instance
    
    def add_message(self, message):
        """添加消息到对话"""
        self.messages.append(message)
        self.update()
    
    def get_last_message(self):
        """获取对话的最后一条消息"""
        return self.messages[-1] if self.messages else None
    
    def get_message_count(self):
        """获取对话的消息数量"""
        return len(self.messages)