#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
待办事项资源类

处理与待办事项相关的HTTP请求，包括创建、查询、更新和删除待办事项。
"""

from flask_restful import Resource, reqparse
from flask import request
from flask_jwt_extended import jwt_required, get_jwt_identity
from server.utils.response_formatter import format_success_response, format_error_response


class TodoResource(Resource):
    """待办事项资源类
    
    处理待办事项相关的HTTP请求，依赖于TodoService实例。
    """
    
    def __init__(self, todo_service):
        """初始化待办事项资源
        
        Args:
            todo_service: TodoService实例
        """
        self.todo_service = todo_service
        self.parser = reqparse.RequestParser()
    
    @jwt_required()
    def get(self, todo_id=None):
        """获取待办事项列表或单个待办事项详情
        
        GET /api/todos - 获取用户的所有待办事项
        GET /api/todos/<todo_id> - 获取单个待办事项详情
        
        查询参数：
            completed: 过滤已完成或未完成的待办事项（可选）
            
        Args:
            todo_id: 待办事项ID（可选）
            
        Returns:
            dict: 待办事项列表或单个待办事项详情
        """
        user_id = get_jwt_identity()
        
        if todo_id:
            # 获取单个待办事项
            todo = self.todo_service.get_todo(todo_id, user_id)
            if not todo:
                return format_error_response('待办事项不存在或无权限访问', '获取待办事项失败', 404)
            return format_success_response({'todo': todo}, '获取待办事项成功'), 200
        else:
            # 获取所有待办事项
            completed = request.args.get('completed', type=bool)
            todos = self.todo_service.get_user_todos(user_id, completed)
            return format_success_response({'todos': todos}, '获取待办事项列表成功'), 200
    
    @jwt_required()
    def post(self):
        """创建新待办事项
        
        POST /api/todos
        
        请求参数：
            title: 待办事项标题
            description: 待办事项描述（可选）
            due_date: 截止日期（可选）
            priority: 优先级（可选，默认medium）
            completed: 完成状态（可选，默认false）
            
        Returns:
            dict: 创建的待办事项信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=True, help='待办事项标题不能为空')
        self.parser.add_argument('title', type=str, required=True, min=1, max=100, help='待办事项标题长度必须在1-100个字符之间')
        self.parser.add_argument('description', type=str, required=False, max=500, help='待办事项描述长度不能超过500个字符')
        self.parser.add_argument('due_date', type=str, required=False, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='截止日期格式不正确，应为ISO 8601格式')
        self.parser.add_argument('priority', type=str, required=False, choices=['high', 'medium', 'low'], default='medium', help='优先级必须是high、medium或low')
        self.parser.add_argument('completed', type=bool, required=False, default=False, help='完成状态必须是布尔值')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        try:
            todo = self.todo_service.create_todo(args, user_id)
            return format_success_response({'todo': todo}, '创建待办事项成功'), 201
        except ValueError as e:
            return format_error_response(str(e), '创建待办事项失败', 400)
        except Exception as e:
            return format_error_response('内部服务器错误', '创建待办事项失败', 500)
    
    @jwt_required()
    def put(self, todo_id):
        """更新待办事项
        
        PUT /api/todos/<todo_id>
        
        请求参数：
            title: 待办事项标题（可选）
            description: 待办事项描述（可选）
            due_date: 截止日期（可选）
            priority: 优先级（可选）
            completed: 完成状态（可选）
            
        Returns:
            dict: 更新后的待办事项信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=False, min=1, max=100, help='待办事项标题长度必须在1-100个字符之间')
        self.parser.add_argument('description', type=str, required=False, max=500, help='待办事项描述长度不能超过500个字符')
        self.parser.add_argument('due_date', type=str, required=False, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='截止日期格式不正确，应为ISO 8601格式')
        self.parser.add_argument('priority', type=str, required=False, choices=['high', 'medium', 'low'], help='优先级必须是high、medium或low')
        self.parser.add_argument('completed', type=bool, required=False, help='完成状态必须是布尔值')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        # 移除空值
        todo_data = {k: v for k, v in args.items() if v is not None}
        
        if not todo_data:
            return format_error_response('至少需要提供一个更新字段', '更新待办事项失败', 400)
        
        updated_todo = self.todo_service.update_todo(todo_id, todo_data, user_id)
        
        if not updated_todo:
            return format_error_response('待办事项不存在或无权限访问', '更新待办事项失败', 404)
        
        return format_success_response({'todo': updated_todo}, '更新待办事项成功'), 200
    
    @jwt_required()
    def patch(self, todo_id):
        """更新待办事项的完成状态
        
        PATCH /api/todos/<todo_id>
        
        请求参数：
            completed: 完成状态
            
        Returns:
            dict: 更新后的待办事项信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('completed', type=bool, required=True, help='完成状态不能为空且必须是布尔值')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        updated_todo = self.todo_service.update_todo_status(todo_id, args['completed'], user_id)
        
        if not updated_todo:
            return format_error_response('待办事项不存在或无权限访问', '更新待办事项状态失败', 404)
        
        return format_success_response({'todo': updated_todo}, '更新待办事项状态成功'), 200
    
    @jwt_required()
    def delete(self, todo_id):
        """删除待办事项
        
        DELETE /api/todos/<todo_id>
        
        Returns:
            dict: 删除结果
        """
        user_id = get_jwt_identity()
        
        success = self.todo_service.delete_todo(todo_id, user_id)
        if not success:
            return format_error_response('待办事项不存在或无权限访问', '删除待办事项失败', 404)
        
        return format_success_response(None, '待办事项删除成功'), 200
