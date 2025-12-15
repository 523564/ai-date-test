#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话存储类

提供对话的持久化存储功能。
"""

import os
from .base_storage import BaseStorage
from ..models.conversation_model import ConversationModel

class ConversationStorage(BaseStorage):
    """对话存储类"""
    
    def __init__(self, data_dir="data/conversation", user_id=None):
        """初始化对话存储
        
        Args:
            data_dir: 数据存储目录
            user_id: 用户ID，用于创建用户专属存储文件
        """
        if user_id:
            file_name = f"conversation_{user_id}.json"
        else:
            file_name = "conversation_default.json"
        
        file_path = os.path.join(data_dir, file_name)
        super().__init__(file_path, ConversationModel)
    
    def get_by_title(self, title):
        """根据标题获取对话"""
        return self.get_all(filter_func=lambda x: title in x['title'])
    
    def get_latest(self, limit=10):
        """获取最新的对话"""
        # 按更新时间排序
        sorted_data = sorted(self.data, 
                           key=lambda x: x['updated_at'], 
                           reverse=True)[:limit]
        return [self.model_class.from_dict(item) for item in sorted_data]