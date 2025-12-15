#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
聊天资源类

处理与聊天相关的HTTP请求，包括发送消息和获取AI回复。
"""

from flask_restful import Resource, reqparse
from flask_jwt_extended import jwt_required, get_jwt_identity
from server.utils.response_formatter import format_success_response, format_error_response


class ChatResource(Resource):
    """聊天资源类
    
    处理聊天相关的HTTP请求，依赖于ChatService实例。
    """
    
    def __init__(self, chat_service):
        """初始化聊天资源
        
        Args:
            chat_service: ChatService实例
        """
        self.chat_service = chat_service
        self.parser = reqparse.RequestParser()
    
    @jwt_required()
    def post(self):
        """发送消息并获取AI回复
        
        POST /api/chat
        
        请求参数：
            conversation_id: 对话ID（可选，如果不存在则创建新对话）
            message: 用户消息
            
        Returns:
            dict: 包含对话ID、用户消息和AI回复的字典
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('conversation_id', type=str, required=False, help='对话ID可选，如果不存在则创建新对话')
        self.parser.add_argument('message', type=str, required=True, help='消息内容不能为空')
        self.parser.add_argument('message', type=str, required=True, min=1, max=2000, help='消息长度必须在1-2000个字符之间')
        
        args = self.parser.parse_args()
        
        try:
            result = self.chat_service.send_message(
                conversation_id=args['conversation_id'],
                message=args['message'],
                user_id=get_jwt_identity()
            )
            return format_success_response(result, '发送消息成功'), 200
        except ValueError as e:
            return format_error_response(str(e), '发送消息失败', 400)
        except Exception as e:
            return format_error_response('内部服务器错误', '发送消息失败', 500)
