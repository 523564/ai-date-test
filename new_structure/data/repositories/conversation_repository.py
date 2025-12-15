#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话存储库类

提供对话的业务数据访问接口。
"""

from .base_repository import BaseRepository
from ..models.conversation_model import ConversationModel
from ..models.message_model import MessageModel
from ..storage.conversation_storage import ConversationStorage

class ConversationRepository(BaseRepository):
    """对话存储库类"""
    
    def __init__(self, data_dir="data/conversation", user_id=None):
        """初始化对话存储库
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID
        """
        storage = ConversationStorage(data_dir=data_dir, user_id=user_id)
        super().__init__(storage)
    
    def create_conversation(self, title, user_id=None):
        """创建新的对话
        
        Args:
            title: 对话标题
            user_id: 用户ID
        
        Returns:
            ConversationModel: 创建的对话
        """
        conversation = ConversationModel(title=title, user_id=user_id)
        if self.create(conversation):
            return conversation
        return None
    
    def get_conversation_by_title(self, title):
        """根据标题获取对话
        
        Args:
            title: 对话标题
        
        Returns:
            list: 对话列表
        """
        return self.storage.get_by_title(title)
    
    def get_latest_conversation(self, limit=10):
        """获取最新的对话
        
        Args:
            limit: 数量限制
        
        Returns:
            list: 对话列表
        """
        return self.storage.get_latest(limit=limit)
    
    def add_message_to_conversation(self, conversation_id, role, content, user_id=None, metadata=None):
        """向对话添加消息
        
        Args:
            conversation_id: 对话ID
            role: 角色 (user/assistant)
            content: 消息内容
            user_id: 用户ID
            metadata: 元数据
        
        Returns:
            bool: 是否成功添加
        """
        # 获取对话
        conversation = self.get_by_id(conversation_id)
        if not conversation:
            return False
        
        # 创建消息
        message = MessageModel(
            role=role,
            content=content,
            conversation_id=conversation_id,
            user_id=user_id,
            metadata=metadata
        )
        
        # 添加消息到对话
        conversation.add_message(message)
        
        # 更新存储
        return self.update(conversation_id, messages=conversation.messages)
    
    def delete_conversation(self, conversation_id):
        """删除对话
        
        Args:
            conversation_id: 对话ID
        
        Returns:
            bool: 是否成功删除
        """
        return self.delete(conversation_id)