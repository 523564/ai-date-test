#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话服务类

负责对话的业务逻辑，处理对话的创建、查询、更新和删除操作。
"""


class ConversationService:
    """对话服务类
    
    处理对话相关的业务逻辑，依赖于ConversationRepository实例。
    """
    
    def __init__(self, conversation_repo):
        """初始化对话服务
        
        Args:
            conversation_repo: ConversationRepository实例
        """
        self.conversation_repo = conversation_repo
    
    def create_conversation(self, title, user_id, initial_message=None):
        """创建新对话
        
        Args:
            title: 对话标题
            user_id: 用户ID
            initial_message: 初始消息（可选）
            
        Returns:
            dict: 创建的对话信息
        """
        if not title or not user_id:
            raise ValueError("标题和用户ID是必填项")
        
        return self.conversation_repo.create_conversation(title, user_id, initial_message)
    
    def get_conversation(self, conversation_id, user_id):
        """获取对话详情
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 对话信息，或None如果不存在或无权限访问
        """
        conversation = self.conversation_repo.get_conversation_by_id(conversation_id)
        if not conversation or conversation["user_id"] != user_id:
            return None
        return conversation
    
    def get_user_conversations(self, user_id):
        """获取用户的所有对话
        
        Args:
            user_id: 用户ID
            
        Returns:
            list: 用户的对话列表
        """
        return self.conversation_repo.get_user_conversations(user_id)
    
    def update_conversation_title(self, conversation_id, title, user_id):
        """更新对话标题
        
        Args:
            conversation_id: 对话ID
            title: 新标题
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 更新后的对话信息，或None如果不存在或无权限访问
        """
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            return None
        
        return self.conversation_repo.update_conversation_title(conversation_id, title)
    
    def delete_conversation(self, conversation_id, user_id):
        """删除对话
        
        Args:
            conversation_id: 对话ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            bool: 删除是否成功
        """
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            return False
        
        return self.conversation_repo.delete_conversation(conversation_id)
    
    def add_message(self, conversation_id, message, user_id):
        """向对话添加消息
        
        Args:
            conversation_id: 对话ID
            message: 消息内容
            user_id: 用户ID（用于权限验证）
            
        Returns:
            dict: 更新后的对话信息，或None如果不存在或无权限访问
        """
        conversation = self.get_conversation(conversation_id, user_id)
        if not conversation:
            return None
        
        # 添加用户消息
        updated_conversation = self.conversation_repo.add_message(
            conversation_id=conversation_id,
            user_id=user_id,
            content=message,
            sender="user"
        )
        
        return updated_conversation
