import os
import json
import uuid
from datetime import datetime

"""
日程数据管理模块

该模块提供了日程数据的核心管理功能，包括：
1. 日程数据的加载与保存
2. 日程的创建、更新、删除
3. 日程的查询与筛选
4. 日程文件的管理

使用JSON文件存储日程数据，确保数据持久化和用户数据隔离。
"""

class ScheduleManager:
    """日程数据管理类
    
    负责日程数据的核心管理功能，包括：
    - 日程数据的加载与保存
    - 日程的创建、更新、删除
    - 日程的查询与筛选
    - 日程文件的管理
    
    属性:
        auth: 用户认证对象，用于验证用户身份和获取用户名
        logger: 日志对象，用于记录操作日志
    """
    
    def __init__(self, auth=None, logger=None):
        """初始化日程管理类
        
        Args:
            auth: 用户认证对象，用于验证用户身份
            logger: 日志对象，用于记录操作日志
        """
        self.auth = auth
        self.logger = logger
    
    def _get_schedule_file(self, user_identifier):
        """获取用户日程文件路径
        
        根据用户标识符（session_id或用户名）获取对应的日程文件路径。
        支持自动从session_id中提取用户名。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            
        Returns:
            str: 用户日程文件的完整路径
        """
        # 如果user_identifier包含下划线，可能是一个session_id
        if isinstance(user_identifier, str) and "_" in user_identifier and self.auth:
            # 尝试验证session_id并获取用户名
            valid, username = self.auth.validate_session(user_identifier)
            if valid:
                # 确保data目录存在
                os.makedirs("data", exist_ok=True)
                # 返回包含用户名的日程文件路径
                return f"data/schedule_{username}.json"
        
        # 如果是用户名或auth不存在，直接使用用户标识符
        username = user_identifier
        if isinstance(user_identifier, str) and "_" in user_identifier:
            # 尝试从session_id中提取用户名（如果auth不可用）
            username = user_identifier.split("_")[0]
        
        # 确保data目录存在
        os.makedirs("data", exist_ok=True)
        # 返回包含用户名的日程文件路径
        return f"data/schedule_{username}.json"
    
    def load_schedules(self, user_identifier):
        """加载用户日程数据
        
        从用户的日程文件中加载所有日程数据。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            
        Returns:
            list: 日程数据列表，格式为[{"id": str, "title": str, ...}, ...]
                  加载失败返回空列表
        """
        try:
            # 获取用户的日程文件路径
            schedule_file = self._get_schedule_file(user_identifier)
            
            # 检查文件是否存在
            if os.path.exists(schedule_file):
                # 读取并解析日程文件
                with open(schedule_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            
            # 文件不存在返回空列表
            return []
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"加载日程失败: {e}", user_identifier)
            return []
    
    def save_schedules(self, user_identifier, schedules):
        """保存用户日程数据
        
        将用户的日程数据保存到对应的日程文件中。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            schedules (list): 日程数据列表，格式为[{"id": str, "title": str, ...}, ...]
            
        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            # 获取用户的日程文件路径
            schedule_file = self._get_schedule_file(user_identifier)
            
            # 将日程数据写入文件
            with open(schedule_file, "w", encoding="utf-8") as f:
                json.dump(schedules, f, ensure_ascii=False, indent=2)
            
            return True
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"保存日程失败: {e}", user_identifier)
            return False
    
    def create_schedule(self, user_identifier, schedule_data):
        """创建新日程
        
        创建一个新的日程条目，并保存到用户的日程列表中。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            schedule_data (dict): 日程数据，包含title、description、start_time等字段
            
        Returns:
            tuple: (bool, dict)
                - bool: 创建成功返回True，失败返回False
                - dict: 创建的日程数据，失败时返回None
        """
        # 加载用户的所有日程
        schedules = self.load_schedules(user_identifier)
        
        # 生成唯一的日程ID
        schedule_id = str(uuid.uuid4())
        
        # 创建日程对象
        schedule = {
            "id": schedule_id,              # 日程唯一标识
            "title": schedule_data.get("title", ""),  # 日程标题
            "description": schedule_data.get("description", ""),  # 日程描述
            "start_time": schedule_data.get("start_time", datetime.now().isoformat()),  # 开始时间
            "end_time": schedule_data.get("end_time", datetime.now().isoformat()),  # 结束时间
            "location": schedule_data.get("location", ""),  # 地点
            "reminder": schedule_data.get("reminder", None),  # 提醒设置
            "created_at": datetime.now().isoformat()  # 创建时间
        }
        
        # 将新日程添加到日程列表
        schedules.append(schedule)
        
        # 保存更新后的日程列表
        success = self.save_schedules(user_identifier, schedules)
        
        if success:
            # 获取用户名
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("info", f"用户 {username} 创建了新日程：{schedule_data.get('title')}", username)
            return success, schedule
        else:
            # 获取用户名
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("error", f"用户 {username} 创建日程失败：{schedule_data.get('title')}", username)
            return success, None
    
    def update_schedule(self, user_identifier, schedule_id, schedule_data):
        """更新日程信息
        
        更新指定ID的日程条目，并保存到用户的日程列表中。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            schedule_id (str): 要更新的日程ID
            schedule_data (dict): 更新后的日程数据，包含需要修改的字段
            
        Returns:
            tuple: (bool, dict)
                - bool: 更新成功返回True，失败返回False
                - dict: 更新后的日程数据，失败时返回None
        """
        # 加载用户的所有日程
        schedules = self.load_schedules(user_identifier)
        
        for i, schedule in enumerate(schedules):
            if schedule["id"] == schedule_id:
                # 更新日程数据
                schedules[i].update(schedule_data)
                updated_schedule = schedules[i]
                
                # 保存更新后的日程列表
                success = self.save_schedules(user_identifier, schedules)
                
                if success:
                    # 获取用户名
                    username = user_identifier
                    if self.auth:
                        valid, username = self.auth.validate_session(user_identifier)
                        if not valid:
                            username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
                    
                    if self.logger:
                        self.logger.log("info", f"用户 {username} 更新了日程：{schedule.get('title')}", username)
                    return success, updated_schedule
                else:
                    # 获取用户名
                    username = user_identifier
                    if self.auth:
                        valid, username = self.auth.validate_session(user_identifier)
                        if not valid:
                            username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
                    
                    if self.logger:
                        self.logger.log("error", f"用户 {username} 更新日程失败：{schedule.get('title')}", username)
                    return success, None
        
        # 获取用户名
        username = user_identifier
        if self.auth:
            valid, username = self.auth.validate_session(user_identifier)
            if not valid:
                username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
        
        if self.logger:
            self.logger.log("warning", f"用户 {username} 更新日程失败：找不到日程ID {schedule_id}", username)
        return False, None
    
    def delete_schedule(self, user_identifier, schedule_id):
        """删除指定ID的日程
        
        删除用户日程列表中指定ID的日程条目。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            schedule_id (str): 要删除的日程ID
            
        Returns:
            bool: 删除成功返回True，失败返回False
        """
        # 加载用户的所有日程
        schedules = self.load_schedules(user_identifier)
        
        # 获取要删除的日程标题，用于日志记录
        schedule_title = ""
        for schedule in schedules:
            if schedule["id"] == schedule_id:
                schedule_title = schedule.get("title", "未知日程")
                break
        
        # 过滤掉要删除的日程
        schedules = [s for s in schedules if s["id"] != schedule_id]
        
        # 保存更新后的日程列表
        success = self.save_schedules(user_identifier, schedules)
        
        if success:
            # 获取用户名
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("info", f"用户 {username} 删除了日程：{schedule_title}", username)
        else:
            # 获取用户名
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("error", f"用户 {username} 删除日程失败：{schedule_title}", username)
        
        return success
    
    def get_schedules_by_date(self, user_identifier, date_str):
        """获取指定日期的所有日程
        
        从用户的日程列表中筛选出指定日期的所有日程，并按开始时间排序。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            date_str (str): 日期字符串，格式与日程的start_time字段匹配
            
        Returns:
            list: 指定日期的日程列表，按开始时间排序
        """
        # 加载用户的所有日程
        schedules = self.load_schedules(user_identifier)
        result = []
        
        # 筛选出指定日期的日程
        for schedule in schedules:
            if date_str in schedule["start_time"]:
                result.append(schedule)
        
        # 按开始时间排序
        result.sort(key=lambda x: x["start_time"])
        return result
    
    def search_schedules(self, user_identifier, keyword):
        """根据关键字搜索日程
        
        从用户的日程列表中搜索包含关键字的日程，搜索范围包括标题、描述和地点。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            keyword (str): 搜索关键字
            
        Returns:
            list: 搜索结果列表，包含所有匹配的日程
        """
        try:
            if not keyword or not keyword.strip():
                return self.load_schedules(user_identifier)
            
            schedules = self.load_schedules(user_identifier)
            keyword = keyword.lower()
            result = []
            
            for schedule in schedules:
                title = schedule.get("title", "").lower()
                description = schedule.get("description", "").lower()
                location = schedule.get("location", "").lower()
                
                if keyword in title or keyword in description or keyword in location:
                    result.append(schedule)
            
            return result
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"搜索日程失败: {e}", user_identifier)
            return []
