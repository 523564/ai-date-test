#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据备份管理器

负责定期备份应用程序数据，防止数据丢失。
支持自动备份和手动备份功能，可配置备份频率和保留策略。
"""

import os
import shutil
import datetime
import time
import threading
from pathlib import Path

from config.config import config_manager


class BackupManager:
    """数据备份管理器类
    
    负责数据的自动备份和手动备份，支持：
    1. 定期自动备份
    2. 手动触发备份
    3. 备份保留策略
    4. 备份恢复功能
    """
    
    def __init__(self, backup_dir="backups", backup_interval=3600, max_backups=10):
        """初始化备份管理器
        
        Args:
            backup_dir: 备份存储目录（可选，默认"backups"）
            backup_interval: 自动备份间隔时间（秒）（可选，默认3600秒=1小时）
            max_backups: 最大保留备份数（可选，默认10个）
        """
        self.backup_dir = backup_dir
        self.backup_interval = backup_interval
        self.max_backups = max_backups
        self.backup_thread = None
        self.is_running = False
        
        # 确保备份目录存在
        self._ensure_backup_dir_exists()
    
    def _ensure_backup_dir_exists(self):
        """确保备份目录存在
        
        如果备份目录不存在，则创建它。
        """
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
    
    def _get_backup_filename(self, timestamp=None):
        """生成备份文件名
        
        Args:
            timestamp: 备份时间戳（可选，默认使用当前时间）
            
        Returns:
            str: 备份文件名
        """
        if timestamp is None:
            timestamp = datetime.datetime.now()
        
        # 格式化时间戳为文件名格式
        timestamp_str = timestamp.strftime("%Y%m%d_%H%M%S")
        return f"backup_{timestamp_str}.zip"
    
    def _get_backup_path(self, filename):
        """获取备份文件的完整路径
        
        Args:
            filename: 备份文件名
            
        Returns:
            str: 备份文件的完整路径
        """
        return os.path.join(self.backup_dir, filename)
    
    def backup_data(self):
        """执行数据备份
        
        备份所有数据文件到指定的备份目录。
        
        Returns:
            str: 备份文件路径
        """
        print(f"[{datetime.datetime.now()}] 开始执行数据备份...")
        
        # 获取当前时间作为备份时间戳
        timestamp = datetime.datetime.now()
        backup_filename = self._get_backup_filename(timestamp)
        backup_path = self._get_backup_path(backup_filename)
        
        try:
            # 备份所有数据文件
            # 1. 备份对话历史文件
            self._backup_file("data/chat_history.json", backup_path)
            
            # 2. 备份用户数据文件
            self._backup_file("data/users.json", backup_path)
            
            # 3. 备份日程数据目录
            self._backup_directory("data/schedule", backup_path)
            
            # 4. 备份待办事项数据目录
            self._backup_directory("data/todo", backup_path)
            
            # 清理旧备份，保留指定数量的最新备份
            self._cleanup_old_backups()
            
            print(f"[{datetime.datetime.now()}] 数据备份完成: {backup_path}")
            return backup_path
        except Exception as e:
            print(f"[{datetime.datetime.now()}] 数据备份失败: {str(e)}")
            raise
    
    def _backup_file(self, source_file, backup_path):
        """备份单个文件
        
        Args:
            source_file: 源文件路径
            backup_path: 备份文件路径
        """
        # 如果源文件不存在，跳过备份
        if not os.path.exists(source_file):
            print(f"[{datetime.datetime.now()}] 源文件不存在，跳过备份: {source_file}")
            return
        
        # 创建备份目录结构
        backup_file_path = os.path.join(self.backup_dir, "temp", source_file)
        os.makedirs(os.path.dirname(backup_file_path), exist_ok=True)
        
        # 复制文件到临时备份目录
        shutil.copy2(source_file, backup_file_path)
    
    def _backup_directory(self, source_dir, backup_path):
        """备份整个目录
        
        Args:
            source_dir: 源目录路径
            backup_path: 备份文件路径
        """
        # 如果源目录不存在，跳过备份
        if not os.path.exists(source_dir):
            print(f"[{datetime.datetime.now()}] 源目录不存在，跳过备份: {source_dir}")
            return
        
        # 创建备份目录结构
        backup_dir_path = os.path.join(self.backup_dir, "temp", source_dir)
        os.makedirs(os.path.dirname(backup_dir_path), exist_ok=True)
        
        # 复制目录到临时备份目录
        shutil.copytree(source_dir, backup_dir_path, dirs_exist_ok=True)
    
    def _cleanup_old_backups(self):
        """清理旧备份
        
        按照保留策略，删除超过最大数量的旧备份。
        """
        # 获取所有备份文件
        backup_files = []
        for file in os.listdir(self.backup_dir):
            if file.endswith(".zip"):
                file_path = os.path.join(self.backup_dir, file)
                # 获取文件的修改时间
                mtime = os.path.getmtime(file_path)
                backup_files.append((file_path, mtime))
        
        # 按照修改时间排序，最新的在后面
        backup_files.sort(key=lambda x: x[1])
        
        # 如果备份数量超过最大保留数，删除最旧的备份
        while len(backup_files) > self.max_backups:
            old_backup = backup_files.pop(0)
            os.remove(old_backup[0])
            print(f"[{datetime.datetime.now()}] 删除旧备份: {old_backup[0]}")
    
    def start_auto_backup(self):
        """启动自动备份
        
        开始定期执行自动备份任务。
        """
        if self.is_running:
            print(f"[{datetime.datetime.now()}] 自动备份已在运行中")
            return
        
        self.is_running = True
        self.backup_thread = threading.Thread(target=self._auto_backup_loop, daemon=True)
        self.backup_thread.start()
        print(f"[{datetime.datetime.now()}] 自动备份已启动，间隔: {self.backup_interval}秒")
    
    def stop_auto_backup(self):
        """停止自动备份
        
        停止定期执行的自动备份任务。
        """
        if not self.is_running:
            print(f"[{datetime.datetime.now()}] 自动备份未在运行中")
            return
        
        self.is_running = False
        if self.backup_thread:
            self.backup_thread.join(timeout=5)
        print(f"[{datetime.datetime.now()}] 自动备份已停止")
    
    def _auto_backup_loop(self):
        """自动备份循环
        
        定期执行备份任务，直到is_running为False。
        """
        while self.is_running:
            try:
                self.backup_data()
            except Exception as e:
                print(f"[{datetime.datetime.now()}] 自动备份失败: {str(e)}")
            
            # 等待指定的备份间隔
            for _ in range(self.backup_interval):
                if not self.is_running:
                    break
                time.sleep(1)
    
    def restore_from_backup(self, backup_filename):
        """从备份中恢复数据
        
        Args:
            backup_filename: 备份文件名
            
        Returns:
            bool: 恢复是否成功
        """
        print(f"[{datetime.datetime.now()}] 开始从备份恢复数据: {backup_filename}")
        
        backup_path = self._get_backup_path(backup_filename)
        
        # 检查备份文件是否存在
        if not os.path.exists(backup_path):
            print(f"[{datetime.datetime.now()}] 备份文件不存在: {backup_path}")
            return False
        
        try:
            # 创建临时目录用于解压缩
            temp_dir = os.path.join(self.backup_dir, "restore_temp")
            os.makedirs(temp_dir, exist_ok=True)
            
            # 解压缩备份文件
            shutil.unpack_archive(backup_path, temp_dir)
            
            # 恢复所有数据文件
            # 1. 恢复对话历史文件
            self._restore_file(os.path.join(temp_dir, "data/chat_history.json"), "data/chat_history.json")
            
            # 2. 恢复用户数据文件
            self._restore_file(os.path.join(temp_dir, "data/users.json"), "data/users.json")
            
            # 3. 恢复日程数据目录
            self._restore_directory(os.path.join(temp_dir, "data/schedule"), "data/schedule")
            
            # 4. 恢复待办事项数据目录
            self._restore_directory(os.path.join(temp_dir, "data/todo"), "data/todo")
            
            # 清理临时目录
            shutil.rmtree(temp_dir)
            
            print(f"[{datetime.datetime.now()}] 数据恢复完成")
            return True
        except Exception as e:
            print(f"[{datetime.datetime.now()}] 数据恢复失败: {str(e)}")
            # 清理临时目录
            temp_dir = os.path.join(self.backup_dir, "restore_temp")
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return False
    
    def _restore_file(self, source_file, target_file):
        """恢复单个文件
        
        Args:
            source_file: 源文件路径（备份中的文件）
            target_file: 目标文件路径
        """
        if not os.path.exists(source_file):
            print(f"[{datetime.datetime.now()}] 备份中不存在源文件，跳过恢复: {source_file}")
            return
        
        # 确保目标目录存在
        os.makedirs(os.path.dirname(target_file), exist_ok=True)
        
        # 复制文件到目标位置
        shutil.copy2(source_file, target_file)
        print(f"[{datetime.datetime.now()}] 恢复文件: {target_file}")
    
    def _restore_directory(self, source_dir, target_dir):
        """恢复整个目录
        
        Args:
            source_dir: 源目录路径（备份中的目录）
            target_dir: 目标目录路径
        """
        if not os.path.exists(source_dir):
            print(f"[{datetime.datetime.now()}] 备份中不存在源目录，跳过恢复: {source_dir}")
            return
        
        # 确保目标目录存在
        os.makedirs(target_dir, exist_ok=True)
        
        # 复制目录到目标位置
        for item in os.listdir(source_dir):
            source_item = os.path.join(source_dir, item)
            target_item = os.path.join(target_dir, item)
            
            if os.path.isdir(source_item):
                shutil.copytree(source_item, target_item, dirs_exist_ok=True)
            else:
                shutil.copy2(source_item, target_item)
        
        print(f"[{datetime.datetime.now()}] 恢复目录: {target_dir}")
    
    def get_backup_list(self):
        """获取备份列表
        
        Returns:
            list: 备份文件列表，按修改时间倒序排列
        """
        backup_files = []
        
        for file in os.listdir(self.backup_dir):
            if file.endswith(".zip"):
                file_path = os.path.join(self.backup_dir, file)
                mtime = os.path.getmtime(file_path)
                backup_files.append({
                    "filename": file,
                    "path": file_path,
                    "size": os.path.getsize(file_path),
                    "modified_time": datetime.datetime.fromtimestamp(mtime).isoformat()
                })
        
        # 按修改时间倒序排列，最新的备份在前
        backup_files.sort(key=lambda x: x["modified_time"], reverse=True)
        
        return backup_files
    
    def get_latest_backup(self):
        """获取最新的备份文件
        
        Returns:
            dict: 最新备份文件信息，或None如果没有备份
        """
        backup_list = self.get_backup_list()
        return backup_list[0] if backup_list else None


# 创建全局备份管理器实例
backup_manager = BackupManager()
