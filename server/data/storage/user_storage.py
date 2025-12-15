#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户存储类

负责用户数据的持久化存储，包含密码哈希和身份验证支持。
"""

import json
import os
import datetime
import uuid
import bcrypt
from filelock import FileLock


class UserStorage:
    """用户存储类
    
    使用JSON文件存储用户数据，支持密码哈希和身份验证功能。
    """
    
    def __init__(self, data_file="data/users.json"):
        """初始化用户存储
        
        Args:
            data_file: 用户数据存储文件路径
        """
        self.data_file = data_file
        self.data_dir = os.path.dirname(data_file)
        self.lock_file = f"{self.data_file}.lock"
        self.lock = FileLock(self.lock_file)
        
        # 添加缓存机制
        self._cache = None
        self._cache_last_updated = None
        self._cache_ttl = 60  # 缓存有效期60秒
        
        # 确保数据目录存在
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        
        # 确保用户数据文件存在
        if not os.path.exists(data_file):
            self._create_default_file()
            self._cache = self._load_users()
            self._cache_last_updated = datetime.datetime.now()
    
    def _create_default_file(self):
        """创建默认的用户数据文件
        
        创建初始的JSON结构，包含users和last_updated字段。
        """
        default_data = {
            "users": {},
            "last_updated": datetime.datetime.now().isoformat()
        }
        self._save_users(default_data)
    
    def _load_users(self):
        """加载所有用户
        
        Returns:
            dict: 包含所有用户的字典
        """
        # 检查缓存是否有效
        now = datetime.datetime.now()
        if (self._cache is not None and 
            self._cache_last_updated is not None and 
            (now - self._cache_last_updated).total_seconds() < self._cache_ttl):
            return self._cache
        
        # 缓存无效，从文件加载
        with self.lock:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 更新缓存
                self._cache = data
                self._cache_last_updated = now
                return data
    
    def _save_users(self, data):
        """保存所有用户
        
        Args:
            data: 要保存的用户数据
        """
        with self.lock:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4, default=str)
            # 清空缓存，确保下次加载时获取最新数据
            self._cache = None
            self._cache_last_updated = None
    
    def _hash_password(self, password):
        """对密码进行哈希处理
        
        Args:
            password: 原始密码
            
        Returns:
            str: 哈希后的密码
        """
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")
    
    def verify_password(self, password, password_hash):
        """验证密码
        
        Args:
            password: 原始密码
            password_hash: 哈希后的密码
            
        Returns:
            bool: 密码是否匹配
        """
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    
    def get_all_users(self):
        """获取所有用户
        
        Returns:
            list: 用户列表
        """
        data = self._load_users()
        return list(data["users"].values())
    
    def get_user(self, user_id):
        """获取单个用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        data = self._load_users()
        return data["users"].get(user_id)
    
    def get_user_by_username(self, username):
        """根据用户名获取用户
        
        Args:
            username: 用户名
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        data = self._load_users()
        for user in data["users"].values():
            if user["username"] == username:
                return user
        return None
    
    def get_user_by_email(self, email):
        """根据邮箱获取用户
        
        Args:
            email: 邮箱
            
        Returns:
            dict: 用户信息，或None如果不存在
        """
        data = self._load_users()
        for user in data["users"].values():
            if user["email"] == email:
                return user
        return None
    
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
        # 检查用户名是否已存在
        existing_user = self.get_user_by_username(username)
        if existing_user:
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        existing_email = self.get_user_by_email(email)
        if existing_email:
            raise ValueError("邮箱已注册")
        
        # 生成唯一的用户ID
        user_id = str(uuid.uuid4())
        now = datetime.datetime.now().isoformat()
        
        # 对密码进行哈希处理
        password_hash = self._hash_password(password)
        
        # 创建用户对象
        user = {
            "user_id": user_id,
            "username": username,
            "email": email,
            "password_hash": password_hash,
            "created_at": now,
            "updated_at": now,
            "last_login": None
        }
        
        # 保存用户
        data = self._load_users()
        data["users"][user_id] = user
        data["last_updated"] = now
        self._save_users(data)
        
        return user
    
    def update_user(self, user_id, user_data):
        """更新用户信息
        
        Args:
            user_id: 用户ID
            user_data: 要更新的用户数据
            
        Returns:
            dict: 更新后的用户信息，或None如果用户不存在
        """
        data = self._load_users()
        if user_id in data["users"]:
            user = data["users"][user_id]
            
            # 更新用户数据
            if "username" in user_data:
                # 检查新用户名是否已存在
                existing_user = self.get_user_by_username(user_data["username"])
                if existing_user and existing_user["user_id"] != user_id:
                    raise ValueError("用户名已存在")
                user["username"] = user_data["username"]
            
            if "email" in user_data:
                # 检查新邮箱是否已存在
                existing_email = self.get_user_by_email(user_data["email"])
                if existing_email and existing_email["user_id"] != user_id:
                    raise ValueError("邮箱已注册")
                user["email"] = user_data["email"]
            
            if "password" in user_data:
                user["password_hash"] = self._hash_password(user_data["password"])
            
            # 更新修改时间
            user["updated_at"] = datetime.datetime.now().isoformat()
            
            # 保存更新
            data["users"][user_id] = user
            data["last_updated"] = user["updated_at"]
            self._save_users(data)
            
            return user
        return None
    
    def delete_user(self, user_id):
        """删除用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 删除是否成功
        """
        data = self._load_users()
        if user_id in data["users"]:
            del data["users"][user_id]
            data["last_updated"] = datetime.datetime.now().isoformat()
            self._save_users(data)
            return True
        return False
    
    def update_last_login(self, user_id):
        """更新用户的最后登录时间
        
        Args:
            user_id: 用户ID
            
        Returns:
            dict: 更新后的用户信息，或None如果用户不存在
        """
        data = self._load_users()
        if user_id in data["users"]:
            user = data["users"][user_id]
            user["last_login"] = datetime.datetime.now().isoformat()
            user["updated_at"] = user["last_login"]
            
            data["users"][user_id] = user
            data["last_updated"] = user["updated_at"]
            self._save_users(data)
            
            return user
        return None
