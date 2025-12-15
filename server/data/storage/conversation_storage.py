#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话存储类

负责对话数据的持久化存储，使用JSON文件格式，兼容现有的chat_history.json。
"""

import json
import os
import datetime
from filelock import FileLock


class ConversationStorage:
    """对话存储类
    
    使用JSON文件存储对话数据，兼容现有chat_history.json格式。
    """
    
    def __init__(self, data_dir="data"):
        """初始化对话存储
        
        Args:
            data_dir: 数据存储目录
        """
        self.data_dir = data_dir
        self.chat_history_file = os.path.join(data_dir, "chat_history.json")
        self.lock_file = f"{self.chat_history_file}.lock"
        self.lock = FileLock(self.lock_file)
        
        # 添加缓存机制
        self._cache = None
        self._cache_last_updated = None
        self._cache_ttl = 60  # 缓存有效期60秒
        
        # 确保数据目录存在
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # 确保聊天历史文件存在
        if not os.path.exists(self.chat_history_file):
            self._create_default_file()
            self._cache = self._load_conversations()
            self._cache_last_updated = datetime.datetime.now()
    
    def _create_default_file(self):
        """创建默认的聊天历史文件
        
        创建初始的JSON结构，包含conversations和last_updated字段。
        """
        default_data = {
            "conversations": {},
            "last_updated": datetime.datetime.now().isoformat()
        }
        self._save_conversations(default_data)
    
    def _load_conversations(self):
        """加载所有对话
        
        Returns:
            dict: 包含所有对话的字典
        """
        # 检查缓存是否有效
        now = datetime.datetime.now()
        if (self._cache is not None and 
            self._cache_last_updated is not None and 
            (now - self._cache_last_updated).total_seconds() < self._cache_ttl):
            return self._cache
        
        # 缓存无效，从文件加载
        with self.lock:
            with open(self.chat_history_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                # 更新缓存
                self._cache = data
                self._cache_last_updated = now
                return data
    
    def _save_conversations(self, data):
        """保存所有对话
        
        Args:
            data: 要保存的对话数据
        """
        with self.lock:
            with open(self.chat_history_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4, default=str)
            # 清空缓存，确保下次加载时获取最新数据
            self._cache = None
            self._cache_last_updated = None
    
    def get_all_conversations(self):
        """获取所有对话
        
        Returns:
            list: 对话列表
        """
        data = self._load_conversations()
        return list(data["conversations"].values())
    
    def get_conversation(self, conversation_id):
        """获取单个对话
        
        Args:
            conversation_id: 对话ID
            
        Returns:
            dict: 对话信息，或None如果不存在
        """
        data = self._load_conversations()
        return data["conversations"].get(conversation_id)
    
    def save_conversation(self, conversation):
        """保存对话
        
        Args:
            conversation: 要保存的对话信息
        """
        data = self._load_conversations()
        data["conversations"][conversation["conversation_id"]] = conversation
        data["last_updated"] = datetime.datetime.now().isoformat()
        self._save_conversations(data)
    
    def delete_conversation(self, conversation_id):
        """删除对话
        
        Args:
            conversation_id: 要删除的对话ID
            
        Returns:
            bool: 删除是否成功
        """
        data = self._load_conversations()
        if conversation_id in data["conversations"]:
            del data["conversations"][conversation_id]
            data["last_updated"] = datetime.datetime.now().isoformat()
            self._save_conversations(data)
            return True
        return False
    
    def add_message(self, conversation_id, message):
        """向对话添加消息
        
        Args:
            conversation_id: 对话ID
            message: 要添加的消息
            
        Returns:
            dict: 更新后的对话信息，或None如果对话不存在
        """
        data = self._load_conversations()
        if conversation_id in data["conversations"]:
            conversation = data["conversations"][conversation_id]
            
            # 确保messages字段存在
            if "messages" not in conversation:
                conversation["messages"] = []
            
            # 添加消息
            conversation["messages"].append(message)
            conversation["last_updated"] = datetime.datetime.now().isoformat()
            
            # 保存更新后的对话
            data["conversations"][conversation_id] = conversation
            data["last_updated"] = datetime.datetime.now().isoformat()
            self._save_conversations(data)
            
            return conversation
        return None
