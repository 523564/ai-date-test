#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础模型类

所有数据模型的基类，提供通用功能。
"""

from datetime import datetime
import uuid

class BaseModel:
    """所有数据模型的基类"""
    
    def __init__(self):
        self.id = str(uuid.uuid4())  # 生成唯一标识符
        self.created_at = datetime.now().isoformat()  # 创建时间
        self.updated_at = datetime.now().isoformat()  # 更新时间
    
    def to_dict(self):
        """将模型转换为字典格式"""
        return {
            'id': self.id,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data):
        """从字典创建模型实例"""
        instance = cls()
        instance.id = data.get('id', str(uuid.uuid4()))
        instance.created_at = data.get('created_at', datetime.now().isoformat())
        instance.updated_at = data.get('updated_at', datetime.now().isoformat())
        return instance
    
    def update(self, **kwargs):
        """更新模型属性"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        self.updated_at = datetime.now().isoformat()  # 更新修改时间