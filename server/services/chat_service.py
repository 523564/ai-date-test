#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天服务类

负责处理聊天功能，包括发送消息和获取AI回复。
"""

import os
import sys

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# 导入DeepSeek API
from chat.deepseek_api import DeepSeekAPI


class ChatService:
    """聊天服务类
    
    处理聊天相关的业务逻辑，包括发送消息和获取AI回复，依赖于ConversationService实例。
    """
    
    def __init__(self, conversation_service):
        """初始化聊天服务
        
        Args:
            conversation_service: ConversationService实例
        """
        self.conversation_service = conversation_service
        self.deepseek_api = DeepSeekAPI()
    
    def send_message(self, conversation_id, message, user_id):
        """发送消息并获取AI回复
        
        Args:
            conversation_id: 对话ID（可选，如果不存在则创建新对话）
            message: 用户消息
            user_id: 用户ID
            
        Returns:
            dict: 包含对话ID、用户消息和AI回复的字典
        """
        # 如果没有对话ID，创建新对话
        if not conversation_id:
            conversation = self.conversation_service.create_conversation(
                title=message[:50] if len(message) > 50 else message,
                user_id=user_id,
                initial_message=message
            )
            conversation_id = conversation["conversation_id"]
        else:
            # 向现有对话添加用户消息
            updated_conversation = self.conversation_service.add_message(
                conversation_id=conversation_id,
                message=message,
                user_id=user_id
            )
            if not updated_conversation:
                raise ValueError("对话不存在或无权限访问")
        
        # 获取对话详情
        conversation = self.conversation_service.get_conversation(conversation_id, user_id)
        if not conversation:
            raise ValueError("对话不存在")
        
        # 使用DeepSeekAPI获取AI回复
        ai_response = self.deepseek_api.send_message(message)
        
        # 将AI回复添加到对话
        self.conversation_service.conversation_repo.add_message(
            conversation_id=conversation_id,
            user_id=user_id,
            content=ai_response,
            sender="assistant"
        )
        
        # 获取更新后的对话
        updated_conversation = self.conversation_service.get_conversation(conversation_id, user_id)
        
        return {
            "conversation_id": conversation_id,
            "user_message": message,
            "ai_response": ai_response,
            "updated_conversation": updated_conversation
        }
