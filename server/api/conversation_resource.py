#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话资源类

处理与对话相关的HTTP请求，包括创建、查询、更新和删除对话。
"""

from flask_restful import Resource, reqparse
from flask_jwt_extended import jwt_required, get_jwt_identity
from typing import Dict, Tuple, Any, Optional
from server.utils.response_formatter import format_success_response, format_error_response


class ConversationResource(Resource):
    """对话资源类
    
    处理对话相关的HTTP请求，依赖于ConversationService实例。
    """
    
    def __init__(self, conversation_service: Any):
        """初始化对话资源
        
        Args:
            conversation_service: ConversationService实例
        """
        self.conversation_service = conversation_service
        self.parser = reqparse.RequestParser()
    
    @jwt_required()
    def get(self, conversation_id: Optional[str] = None) -> Tuple[Dict[str, Any], int]:
        """获取对话列表或单个对话详情
        
        GET /api/conversations - 获取用户的所有对话
        GET /api/conversations/<conversation_id> - 获取单个对话详情
        
        Args:
            conversation_id: 对话ID（可选）
            
        Returns:
            dict: 对话列表或单个对话详情
        """
        user_id = get_jwt_identity()
        
        if conversation_id:
            # 获取单个对话
            conversation = self.conversation_service.get_conversation(conversation_id, user_id)
            if not conversation:
                return format_error_response('对话不存在或无权限访问', '获取对话失败', 404)
            return format_success_response({'conversation': conversation}, '获取对话成功'), 200
        else:
            # 获取所有对话
            conversations = self.conversation_service.get_user_conversations(user_id)
            return format_success_response({'conversations': conversations}, '获取对话列表成功'), 200
    
    @jwt_required()
    def post(self) -> Tuple[Dict[str, Any], int]:
        """创建新对话
        
        POST /api/conversations
        
        请求参数：
            title: 对话标题
            initial_message: 初始消息（可选）
            
        Returns:
            dict: 创建的对话信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=True, help='对话标题不能为空')
        self.parser.add_argument('title', type=str, required=True, min=1, max=100, help='对话标题长度必须在1-100个字符之间')
        self.parser.add_argument('initial_message', type=str, required=False, max=1000, help='初始消息长度不能超过1000个字符')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        try:
            conversation = self.conversation_service.create_conversation(
                title=args['title'],
                user_id=user_id,
                initial_message=args['initial_message']
            )
            return format_success_response({'conversation': conversation}, '创建对话成功'), 201
        except ValueError as e:
            return format_error_response(str(e), '创建对话失败', 400)
        except Exception as e:
            return format_error_response('内部服务器错误', '创建对话失败', 500)
    
    @jwt_required()
    def put(self, conversation_id: str) -> Tuple[Dict[str, Any], int]:
        """更新对话标题
        
        PUT /api/conversations/<conversation_id>
        
        请求参数：
            title: 新对话标题
            
        Returns:
            dict: 更新后的对话信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=True, help='对话标题不能为空')
        self.parser.add_argument('title', type=str, required=True, min=1, max=100, help='对话标题长度必须在1-100个字符之间')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        updated_conversation = self.conversation_service.update_conversation_title(
            conversation_id=conversation_id,
            title=args['title'],
            user_id=user_id
        )
        
        if not updated_conversation:
            return format_error_response('对话不存在或无权限访问', '更新对话失败', 404)
        
        return format_success_response({'conversation': updated_conversation}, '更新对话成功'), 200
    
    @jwt_required()
    def delete(self, conversation_id: str) -> Tuple[Dict[str, Any], int]:
        """删除对话
        
        DELETE /api/conversations/<conversation_id>
        
        Returns:
            dict: 删除结果
        """
        user_id = get_jwt_identity()
        
        success = self.conversation_service.delete_conversation(conversation_id, user_id)
        if not success:
            return format_error_response('对话不存在或无权限访问', '删除对话失败', 404)
        
        return format_success_response(None, '对话删除成功'), 200
