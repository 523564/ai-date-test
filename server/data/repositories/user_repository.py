#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户仓储类

负责用户数据的访问逻辑，作为服务层和存储层之间的中间层。
"""


class UserRepository:
    """用户仓储类
    
    提供用户数据的CRUD操作，依赖于UserStorage实例。
    """
    
    def __init__(self, storage):
        """初始化用户仓储
        
        Args:
            storage: UserStorage实例
        """
        self.storage = storage
    
    def get_all_users(self):
        """获取所有用户
        
        Returns:
            list: 用户列表
        """
        return self.storage.get_all_users()
    
    def get_user_by_id(self, user_id):
        """根据ID获取用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        return self.storage.get_user(user_id)
    
    def get_user_by_username(self, username):
        """根据用户名获取用户
        
        Args:
            username: 用户名
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        return self.storage.get_user_by_username(username)
    
    def get_user_by_email(self, email):
        """根据邮箱获取用户
        
        Args:
            email: 邮箱
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        return self.storage.get_user_by_email(email)
    
    def create_user(self, username, password, email):
        """创建新用户
        
        Args:
            username: 用户名
            password: 密码
            email: 邮箱
            
        Returns:
            dict: 创建的用户信息
            
        Raises:
            ValueError: 如果用户名或邮箱已存在
        """
        return self.storage.create_user(username, password, email)
    
    def update_user(self, user_id, user_data):
        """更新用户信息
        
        Args:
            user_id: 用户ID
            user_data: 要更新的用户数据
            
        Returns:
            dict: 更新后的用户信息，或None如果用户不存在
        """
        return self.storage.update_user(user_id, user_data)
    
    def delete_user(self, user_id):
        """删除用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
        """
        return self.storage.delete_user(user_id)
    
    def verify_password(self, username, password):
        """验证用户密码
        
        Args:
            username: 用户名
            password: 密码
            
        Returns:
            tuple: (bool, dict) - 验证结果和用户信息
        """
        user = self.get_user_by_username(username)
        if not user:
            return False, None
        
        is_valid = self.storage.verify_password(password, user["password_hash"])
        if is_valid:
            self.storage.update_last_login(user["user_id"])
        
        return is_valid, user
    
    def update_last_login(self, user_id):
        """更新用户的最后登录时间
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 更新后的用户信息，或None如果用户不存在
        """
        return self.storage.update_last_login(user_id)
