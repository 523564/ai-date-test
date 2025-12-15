#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础存储类

所有数据存储的基类，提供通用的CRUD操作接口。
"""

import json
import os
from datetime import datetime

class BaseStorage:
    """基础存储类，提供通用的CRUD操作"""
    
    def __init__(self, file_path, model_class):
        self.file_path = file_path  # 存储文件路径
        self.model_class = model_class  # 数据模型类
        self.data = self._load_data()  # 加载数据到内存
    
    def _load_data(self):
        """从文件加载数据"""
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"加载数据失败: {e}")
        return []
    
    def _save_data(self):
        """将数据保存到文件"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False
    
    def create(self, item):
        """创建新项"""
        item_dict = item.to_dict() if hasattr(item, 'to_dict') else item
        self.data.append(item_dict)
        return self._save_data()
    
    def get_all(self, filter_func=None):
        """获取所有项，支持过滤"""
        items = self.data.copy()
        if filter_func:
            items = [item for item in items if filter_func(item)]
        return [self.model_class.from_dict(item) for item in items]
    
    def get_by_id(self, item_id):
        """根据ID获取项"""
        for item_dict in self.data:
            if item_dict.get('id') == item_id:
                return self.model_class.from_dict(item_dict)
        return None
    
    def update(self, item_id, **kwargs):
        """更新项"""
        for i, item_dict in enumerate(self.data):
            if item_dict.get('id') == item_id:
                # 创建模型实例并更新
                item = self.model_class.from_dict(item_dict)
                item.update(**kwargs)
                self.data[i] = item.to_dict()
                return self._save_data()
        return False
    
    def delete(self, item_id):
        """删除项"""
        self.data = [item for item in self.data if item.get('id') != item_id]
        return self._save_data()
    
    def count(self, filter_func=None):
        """获取项的数量，支持过滤"""
        if filter_func:
            return len([item for item in self.data if filter_func(item)])
        return len(self.data)