#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证资源类

处理与用户认证相关的HTTP请求，包括注册和登录。
"""

from flask_restful import Resource, reqparse
from flask_jwt_extended import jwt_required, get_jwt_identity
from typing import Dict, Tuple, Any
from server.utils.response_formatter import format_success_response, format_error_response


class AuthResource(Resource):
    """认证资源类
    
    处理用户认证相关的HTTP请求，依赖于UserService实例。
    """
    
    def __init__(self, user_service: Any):
        """初始化认证资源
        
        Args:
            user_service: UserService实例
        """
        self.user_service = user_service
        self.parser = reqparse.RequestParser()
    
    def post(self) -> Tuple[Dict[str, Any], int]:
        """用户注册或登录
        
        POST /api/register - 用户注册
        POST /api/login - 用户登录
        POST /api/refresh - 刷新访问令牌
        
        Returns:
            dict: 注册、登录或刷新令牌结果
        """
        from flask import request
        path = request.path
        
        if '/register' in path:
            return self._register()
        elif '/login' in path:
            return self._login()
        elif '/refresh' in path:
            return self._refresh()
        else:
            return format_error_response('无效的请求路径', '请求失败', 400)
    
    def _register(self) -> Tuple[Dict[str, Any], int]:
        """用户注册
        
        Returns:
            dict: 注册结果
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('username', type=str, required=True, help='用户名不能为空')
        self.parser.add_argument('username', type=str, required=True, min=3, max=20, help='用户名长度必须在3-20个字符之间')
        self.parser.add_argument('password', type=str, required=True, help='密码不能为空')
        self.parser.add_argument('password', type=str, required=True, min=6, help='密码长度不能少于6个字符')
        self.parser.add_argument('email', type=str, required=True, help='邮箱不能为空')
        self.parser.add_argument('email', type=str, required=True, regex='^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', help='邮箱格式不正确')
        
        args = self.parser.parse_args()
        
        try:
            user = self.user_service.register_user(
                username=args['username'],
                password=args['password'],
                email=args['email']
            )
            return format_success_response({'user': user}, '注册成功'), 201
        except ValueError as e:
            return format_error_response(str(e), '注册失败', 400)
        except Exception as e:
            print(f"注册错误: {e}")
            return format_error_response('内部服务器错误', '注册失败', 500)
    
    def _login(self) -> Tuple[Dict[str, Any], int]:
        """用户登录
        
        Returns:
            dict: 登录结果
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('username', type=str, required=True, help='用户名不能为空')
        self.parser.add_argument('password', type=str, required=True, help='密码不能为空')
        
        args = self.parser.parse_args()
        
        try:
            result = self.user_service.login_user(
                username=args['username'],
                password=args['password']
            )
            return format_success_response(result, '登录成功'), 200
        except ValueError as e:
            return format_error_response(str(e), '登录失败', 401)
        except Exception as e:
            print(f"登录错误: {e}")
            return format_error_response('内部服务器错误', '登录失败', 500)
    
    @jwt_required(refresh=True)
    def _refresh(self) -> Tuple[Dict[str, Any], int]:
        """刷新访问令牌
        
        Returns:
            dict: 包含新访问令牌的字典
        """
        try:
            # 获取当前用户ID
            current_user = get_jwt_identity()
            
            # 生成新的访问令牌
            result = self.user_service.refresh_token(current_user)
            
            return format_success_response(result, '令牌刷新成功'), 200
        except Exception as e:
            print(f"令牌刷新错误: {e}")
            return format_error_response('内部服务器错误', '令牌刷新失败', 500)
