#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天消息数据模型

定义聊天消息的数据结构和操作方法。
"""

from .base_model import BaseModel
from datetime import datetime

class MessageModel(BaseModel):
    """聊天消息数据模型"""
    
    def __init__(self, role, content, conversation_id, user_id=None, metadata=None):
        super().__init__()
        self.role = role  # 角色: user, assistant
        self.content = content  # 消息内容
        self.conversation_id = conversation_id  # 所属对话ID
        self.user_id = user_id  # 所属用户ID
        self.metadata = metadata or {}  # 附加元数据
    
    def to_dict(self):
        """将模型转换为字典格式"""
        data = super().to_dict()
        data.update({
            'role': self.role,
            'content': self.content,
            'conversation_id': self.conversation_id,
            'user_id': self.user_id,
            'metadata': self.metadata
        })
        return data
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建模型实例"""
        instance = cls(
            role=data.get('role', 'user'),
            content=data.get('content', ''),
            conversation_id=data.get('conversation_id', ''),
            user_id=data.get('user_id'),
            metadata=data.get('metadata', {})
        )
        # 使用父类方法设置公共属性
        instance.id = data.get('id', instance.id)
        instance.created_at = data.get('created_at', instance.created_at)
        instance.updated_at = data.get('updated_at', instance.updated_at)
        return instance