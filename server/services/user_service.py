#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户服务类

负责处理用户注册、登录和信息管理等业务逻辑。
"""

from flask_jwt_extended import create_access_token, create_refresh_token


class UserService:
    """用户服务类
    
    处理用户相关的业务逻辑，依赖于UserRepository实例。
    """
    
    def __init__(self, user_repo):
        """初始化用户服务
        
        Args:
            user_repo: UserRepository实例
        """
        self.user_repo = user_repo
    
    def register_user(self, username, password, email):
        """注册新用户
        
        Args:
            username: 用户名
            password: 密码
            email: 邮箱
            
        Returns:
            dict: 创建的用户信息
            
        Raises:
            ValueError: 如果用户名或邮箱已存在
        """
        # 创建用户
        user = self.user_repo.create_user(username, password, email)
        
        # 移除敏感信息
        user.pop("password_hash")
        
        return user
    
    def login_user(self, username, password):
        """用户登录
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            dict: 包含访问令牌、刷新令牌和用户信息的字典
        """
        # 验证密码
        is_valid, user = self.user_repo.verify_password(username, password)
        if not is_valid:
            raise ValueError("用户名或密码错误")
        
        # 创建访问令牌和刷新令牌
        access_token = create_access_token(identity=user["user_id"])
        refresh_token = create_refresh_token(identity=user["user_id"])
        
        # 移除敏感信息
        user.pop("password_hash")
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": user
        }
    
    def refresh_token(self, identity):
        """刷新访问令牌
        
        Args:
            identity: 用户ID
            
        Returns:
            dict: 包含新访问令牌的字典
        """
        # 创建新的访问令牌
        access_token = create_access_token(identity=identity)
        
        return {
            "access_token": access_token
        }
    
    def get_user(self, user_id):
        """获取用户信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        user = self.user_repo.get_user_by_id(user_id)
        if user:
            user.pop("password_hash")
        return user
    
    def update_user(self, user_id, user_data):
        """更新用户信息
        
        Args:
            user_id: 用户ID
            user_data: 要更新的用户数据
            
        Returns:
            dict: 更新后的用户信息，或None如果用户不存在
        """
        user = self.user_repo.update_user(user_id, user_data)
        if user:
            user.pop("password_hash")
        return user
    
    def delete_user(self, user_id):
        """删除用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
        """
        return self.user_repo.delete_user(user_id)
