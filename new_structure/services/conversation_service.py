#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话服务类

封装对话的核心业务逻辑，提供更高级别的服务接口。
"""

from ..core.dependency_injector import inject

class ConversationService:
    """对话服务类"""
    
    def __init__(self, repository=None, data_dir="data/conversation", user_id=None):
        """初始化对话服务
        
        Args:
            repository: 对话存储库实例（可选，用于依赖注入）
            data_dir: 数据存储目录（当repository为None时使用）
            user_id: 用户ID（当repository为None时使用）
        """
        if repository:
            self.repository = repository
        else:
            # 使用依赖注入获取存储库实例
            self.repository = inject("data.repositories.conversation_repository", data_dir=data_dir, user_id=user_id)
    
    def create_conversation(self, title, messages=None):
        """创建对话
        
        Args:
            title: 对话标题
            messages: 对话消息列表
        
        Returns:
            dict: 创建的对话信息
        """
        # 验证输入
        if not title:
            return {"success": False, "message": "标题不能为空"}
        
        # 创建对话
        conversation = self.repository.create_conversation(title, messages)
        
        if conversation:
            return {"success": True, "message": "对话创建成功", "conversation": conversation.to_dict()}
        return {"success": False, "message": "对话创建失败"}
    
    def get_all_conversations(self):
        """获取所有对话
        
        Returns:
            dict: 对话列表
        """
        conversations = self.repository.get_all()
        return {
            "success": True, 
            "message": "获取对话成功", 
            "conversations": [conversation.to_dict() for conversation in conversations]
        }
    
    def get_conversation_by_id(self, conversation_id):
        """根据ID获取对话
        
        Args:
            conversation_id: 对话ID
        
        Returns:
            dict: 对话信息
        """
        conversation = self.repository.get_by_id(conversation_id)
        if conversation:
            return {
                "success": True, 
                "message": "获取对话成功", 
                "conversation": conversation.to_dict()
            }
        return {"success": False, "message": "对话不存在"}
    
    def get_conversation_by_title(self, title):
        """根据标题获取对话
        
        Args:
            title: 对话标题
        
        Returns:
            dict: 对话列表
        """
        conversations = self.repository.get_conversation_by_title(title)
        return {
            "success": True, 
            "message": "获取对话成功", 
            "conversations": [conversation.to_dict() for conversation in conversations]
        }
    
    def get_latest_conversations(self, limit=10):
        """获取最新对话
        
        Args:
            limit: 返回数量限制
        
        Returns:
            dict: 对话列表
        """
        conversations = self.repository.get_latest_conversations(limit)
        return {
            "success": True, 
            "message": "获取最新对话成功", 
            "conversations": [conversation.to_dict() for conversation in conversations]
        }
    
    def add_message_to_conversation(self, conversation_id, message):
        """向对话添加消息
        
        Args:
            conversation_id: 对话ID
            message: 消息内容
        
        Returns:
            dict: 操作结果
        """
        success = self.repository.add_message_to_conversation(conversation_id, message)
        if success:
            return {"success": True, "message": "消息添加成功"}
        return {"success": False, "message": "添加消息失败"}
    
    def delete_conversation(self, conversation_id):
        """删除对话
        
        Args:
            conversation_id: 对话ID
        
        Returns:
            dict: 操作结果
        """
        success = self.repository.delete(conversation_id)
        if success:
            return {"success": True, "message": "对话删除成功"}
        return {"success": False, "message": "删除对话失败"}