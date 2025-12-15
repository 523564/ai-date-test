#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
优化的数据存储类

提供批处理操作和异步I/O功能，减少频繁的文件写入，提高性能。
"""

import json
import os
import asyncio
from datetime import datetime
from threading import Lock

class OptimizedStorage:
    """优化的数据存储类，提供批处理和异步I/O功能"""
    
    def __init__(self, file_path, model_class, batch_size=10, flush_interval=5):
        """初始化优化的存储
        
        Args:
            file_path: 存储文件路径
            model_class: 数据模型类
            batch_size: 批处理大小
            flush_interval: 自动刷新间隔（秒）
        """
        self.file_path = file_path  # 存储文件路径
        self.model_class = model_class  # 数据模型类
        self.batch_size = batch_size  # 批处理大小
        self.flush_interval = flush_interval  # 自动刷新间隔
        self.lock = Lock()  # 线程锁，保证线程安全
        self.data = self._load_data()  # 加载数据到内存
        self.pending_changes = []  # 待处理的变更
        self.last_flush = datetime.now()  # 上次刷新时间
        
        # 启动自动刷新任务
        self._start_auto_flush()
    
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
    
    async def _async_save_data(self):
        """异步保存数据"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"异步保存数据失败: {e}")
            return False
    
    def _process_batch(self):
        """处理批处理操作"""
        with self.lock:
            if not self.pending_changes:
                return
            
            # 应用所有待处理的变更
            for change in self.pending_changes:
                action = change['action']
                
                if action == 'create':
                    self.data.append(change['item'])
                elif action == 'update':
                    for i, item in enumerate(self.data):
                        if item['id'] == change['item_id']:
                            self.data[i] = change['item']
                            break
                elif action == 'delete':
                    self.data = [item for item in self.data if item['id'] != change['item_id']]
            
            # 清空待处理变更
            self.pending_changes = []
            
            # 保存数据
            self._save_data()
            self.last_flush = datetime.now()
    
    def _start_auto_flush(self):
        """启动自动刷新任务"""
        def auto_flush():
            while True:
                try:
                    current_time = datetime.now()
                    if (current_time - self.last_flush).total_seconds() >= self.flush_interval:
                        self._process_batch()
                except Exception as e:
                    print(f"自动刷新失败: {e}")
                # 等待一段时间再检查
                import time
                time.sleep(1)
        
        # 在后台线程中运行自动刷新
        import threading
        thread = threading.Thread(target=auto_flush, daemon=True)
        thread.start()
    
    def create(self, item):
        """创建新项，支持批处理"""
        item_dict = item.to_dict() if hasattr(item, 'to_dict') else item
        
        with self.lock:
            # 添加到待处理变更
            self.pending_changes.append({
                'action': 'create',
                'item': item_dict
            })
            
            # 如果达到批处理大小，立即处理
            if len(self.pending_changes) >= self.batch_size:
                self._process_batch()
            
            return True
    
    def update(self, item_id, **kwargs):
        """更新项，支持批处理"""
        with self.lock:
            # 查找要更新的项
            for i, item_dict in enumerate(self.data):
                if item_dict.get('id') == item_id:
                    # 创建更新后的项
                    updated_item = item_dict.copy()
                    updated_item.update(kwargs)
                    updated_item['updated_at'] = datetime.now().isoformat()
                    
                    # 添加到待处理变更
                    self.pending_changes.append({
                        'action': 'update',
                        'item_id': item_id,
                        'item': updated_item
                    })
                    
                    # 如果达到批处理大小，立即处理
                    if len(self.pending_changes) >= self.batch_size:
                        self._process_batch()
                    
                    return True
        
        return False
    
    def delete(self, item_id):
        """删除项，支持批处理"""
        with self.lock:
            # 添加到待处理变更
            self.pending_changes.append({
                'action': 'delete',
                'item_id': item_id
            })
            
            # 如果达到批处理大小，立即处理
            if len(self.pending_changes) >= self.batch_size:
                self._process_batch()
            
            return True
    
    def flush(self):
        """立即刷新所有待处理的变更"""
        self._process_batch()
    
    def get_all(self, filter_func=None):
        """获取所有项，支持过滤"""
        with self.lock:
            items = self.data.copy()
            if filter_func:
                items = [item for item in items if filter_func(item)]
            return [self.model_class.from_dict(item) for item in items]
    
    def get_by_id(self, item_id):
        """根据ID获取项"""
        with self.lock:
            for item_dict in self.data:
                if item_dict.get('id') == item_id:
                    return self.model_class.from_dict(item_dict)
            return None
    
    def count(self, filter_func=None):
        """获取项的数量，支持过滤"""
        with self.lock:
            if filter_func:
                return len([item for item in self.data if filter_func(item)])
            return len(self.data)