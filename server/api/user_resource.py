#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户资源类

处理与用户相关的HTTP请求，包括注册、登录和信息管理。
"""

from flask_restful import Resource, reqparse
from flask_jwt_extended import jwt_required, get_jwt_identity


class UserResource(Resource):
    """用户资源类
    
    处理用户相关的HTTP请求，依赖于UserService实例。
    """
    
    def __init__(self, user_service):
        """初始化用户资源
        
        Args:
            user_service: UserService实例
        """
        self.user_service = user_service
        self.parser = reqparse.RequestParser()
    
    @jwt_required()
    def get(self, user_id=None):
        """获取用户信息
        
        GET /api/users/<user_id> - 获取用户信息
        
        Args:
            user_id: 用户ID（可选，如果不提供则获取当前登录用户的信息）
            
        Returns:
            dict: 用户信息
        """
        current_user_id = get_jwt_identity()
        
        # 如果没有提供用户ID，获取当前登录用户的信息
        target_user_id = user_id or current_user_id
        
        # 只能获取自己的信息
        if target_user_id != current_user_id:
            return {'error': '无权限访问该用户信息'}, 403
        
        user = self.user_service.get_user(target_user_id)
        if not user:
            return {'error': '用户不存在'}, 404
        
        return {'user': user}, 200
    
    def post(self, action=None):
        """用户注册或登录
        
        POST /api/register - 用户注册
        POST /api/login - 用户登录
        
        Returns:
            dict: 注册或登录结果
        """
        # 获取请求路径
        from flask import request
        path = request.path
        
        if '/register' in path:
            return self._register()
        elif '/login' in path:
            return self._login()
        else:
            return {'error': '无效的请求路径'}, 400
    
    def _register(self):
        """用户注册
        
        Returns:
            dict: 注册结果
        """
        self.parser.add_argument('username', type=str, required=True)
        self.parser.add_argument('password', type=str, required=True)
        self.parser.add_argument('email', type=str, required=True)
        
        args = self.parser.parse_args()
        
        try:
            user = self.user_service.register_user(
                username=args['username'],
                password=args['password'],
                email=args['email']
            )
            return {'message': '注册成功', 'user': user}, 201
        except ValueError as e:
            return {'error': str(e)}, 400
        except Exception as e:
            return {'error': '内部服务器错误'}, 500
    
    def _login(self):
        """用户登录
        
        Returns:
            dict: 登录结果
        """
        self.parser.add_argument('username', type=str, required=True)
        self.parser.add_argument('password', type=str, required=True)
        
        args = self.parser.parse_args()
        
        try:
            result = self.user_service.login_user(
                username=args['username'],
                password=args['password']
            )
            return {'message': '登录成功', **result}, 200
        except ValueError as e:
            return {'error': str(e)}, 401
        except Exception as e:
            return {'error': '内部服务器错误'}, 500
    
    @jwt_required()
    def put(self, user_id):
        """更新用户信息
        
        PUT /api/users/<user_id>
        
        请求参数：
            username: 用户名（可选）
            email: 邮箱（可选）
            password: 密码（可选）
            
        Returns:
            dict: 更新后的用户信息
        """
        current_user_id = get_jwt_identity()
        
        # 只能更新自己的信息
        if user_id != current_user_id:
            return {'error': '无权限更新该用户信息'}, 403
        
        self.parser.add_argument('username', type=str, required=False)
        self.parser.add_argument('email', type=str, required=False)
        self.parser.add_argument('password', type=str, required=False)
        
        args = self.parser.parse_args()
        
        # 移除空值
        user_data = {k: v for k, v in args.items() if v is not None}
        
        if not user_data:
            return {'error': '至少需要提供一个更新字段'}, 400
        
        updated_user = self.user_service.update_user(user_id, user_data)
        if not updated_user:
            return {'error': '用户不存在'}, 404
        
        return {'message': '用户信息更新成功', 'user': updated_user}, 200
    
    @jwt_required()
    def delete(self, user_id):
        """删除用户
        
        DELETE /api/users/<user_id>
        
        Returns:
            dict: 删除结果
        """
        current_user_id = get_jwt_identity()
        
        # 只能删除自己的账户
        if user_id != current_user_id:
            return {'error': '无权限删除该用户'}, 403
        
        success = self.user_service.delete_user(user_id)
        if not success:
            return {'error': '用户不存在'}, 404
        
        return {'message': '用户删除成功'}, 200
