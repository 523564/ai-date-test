import os
import json
import uuid
from datetime import datetime

"""
待办事项数据管理模块

该模块提供了待办事项数据的核心管理功能，包括：
1. 待办事项数据的加载与保存
2. 待办事项的创建、更新、删除和标记完成
3. 待办事项的查询与筛选
4. 待办事项文件的管理

使用JSON文件存储待办事项数据，确保数据持久化和用户数据隔离。
"""

class TodoManager:
    """待办事项数据管理类
    
    负责待办事项数据的核心管理功能，包括：
    - 待办事项数据的加载与保存
    - 待办事项的创建、更新、删除和标记完成
    - 待办事项的查询与筛选
    - 待办事项文件的管理
    
    属性:
        auth: 用户认证对象，用于验证用户身份和获取用户名
        logger: 日志对象，用于记录操作日志
    """
    
    def __init__(self, auth=None, logger=None):
        """初始化待办事项管理类
        
        Args:
            auth: 用户认证对象，用于验证用户身份
            logger: 日志对象，用于记录操作日志
        """
        self.auth = auth
        self.logger = logger
    
    def _get_todo_file(self, user_identifier):
        """获取用户待办事项文件路径
        
        根据用户标识符（session_id或用户名）获取对应的待办事项文件路径。
        支持自动从session_id中提取用户名。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            
        Returns:
            str: 用户待办事项文件的完整路径
        """
        # 如果user_identifier包含下划线，可能是一个session_id
        if isinstance(user_identifier, str) and "_" in user_identifier and self.auth:
            # 尝试验证session_id并获取用户名
            valid, username = self.auth.validate_session(user_identifier)
            if valid:
                # 确保data目录存在
                os.makedirs("data", exist_ok=True)
                # 返回包含用户名的待办事项文件路径
                return f"data/todo_{username}.json"
        
        # 如果是用户名或auth不存在，直接使用用户标识符
        username = user_identifier
        if isinstance(user_identifier, str) and "_" in user_identifier:
            # 尝试从session_id中提取用户名（如果auth不可用）
            username = user_identifier.split("_")[0]
        
        # 确保data目录存在
        os.makedirs("data", exist_ok=True)
        # 返回包含用户名的待办事项文件路径
        return f"data/todo_{username}.json"
    
    def load_todos(self, user_identifier):
        """加载用户待办事项数据
        
        从用户的待办事项文件中加载所有待办事项数据。
        支持通过session_id或用户名加载对应用户的待办事项。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            
        Returns:
            list: 待办事项数据列表，格式为[{"id": str, "title": str, "description": str, "due_date": str, 
                  "priority": str, "status": str, "created_at": str}, ...]
                  加载失败时返回空列表
        """
        try:
            # 获取用户的待办事项文件路径
            todo_file = self._get_todo_file(user_identifier)
            
            # 检查文件是否存在
            if os.path.exists(todo_file):
                # 读取并解析待办事项文件
                with open(todo_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            
            # 文件不存在返回空列表
            return []
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"加载待办事项失败: {e}", user_identifier)
            return []
    
    def save_todos(self, user_identifier, todos):
        """保存用户待办事项
        
        将用户的待办事项数据保存到对应的文件中。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            todos (list): 待办事项数据列表，格式为[{"id": str, "title": str, ...}, ...]
            
        Returns:
            bool: 保存成功返回True，失败返回False
        """
        try:
            # 获取用户的待办事项文件路径
            todo_file = self._get_todo_file(user_identifier)
            
            # 将待办事项数据写入文件，确保中文正常显示并格式化输出
            with open(todo_file, "w", encoding="utf-8") as f:
                json.dump(todos, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            if self.logger:
                self.logger.log("error", f"保存待办事项失败: {e}", user_identifier)
            return False
    
    def create_todo(self, user_identifier, todo_data):
        """创建新待办事项
        
        为用户创建一个新的待办事项，并保存到文件中。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            todo_data (dict): 待办事项数据，包含title、description、due_date等字段
            
        Returns:
            tuple: (bool, dict)
                - bool: 创建成功返回True，失败返回False
                - dict: 创建的待办事项对象，失败时返回None
        """
        # 加载用户现有的所有待办事项
        todos = self.load_todos(user_identifier)
        
        # 生成唯一ID
        todo_id = str(uuid.uuid4())
        
        # 创建待办事项对象，设置默认值
        todo = {
            "id": todo_id,
            "title": todo_data.get("title", ""),  # 标题，必填
            "description": todo_data.get("description", ""),  # 描述，可选
            "due_date": todo_data.get("due_date", datetime.now().isoformat()),  # 截止日期，默认为当前时间
            "priority": todo_data.get("priority", "medium"),  # 优先级：high, medium, low
            "status": "pending",  # 状态：pending, completed
            "created_at": datetime.now().isoformat()  # 创建时间
        }
        
        # 将新待办事项添加到列表中
        todos.append(todo)
        
        # 保存更新后的待办事项列表
        success = self.save_todos(user_identifier, todos)
        
        if success:
            # 记录操作日志
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("info", f"用户 {username} 创建了新待办事项：{todo_data.get('title')}", username)
            return success, todo
        else:
            # 记录失败日志
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("error", f"用户 {username} 创建待办事项失败：{todo_data.get('title')}", username)
            return success, None
    
    def update_todo(self, user_identifier, todo_id, todo_data):
        """更新待办事项
        
        根据ID更新用户的待办事项信息。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            todo_id (str): 待办事项的唯一ID
            todo_data (dict): 要更新的待办事项数据，如{"title": "新标题", "status": "completed"}
            
        Returns:
            tuple: (bool, dict)
                - bool: 更新成功返回True，失败返回False
                - dict: 更新后的待办事项对象，失败时返回None
        """
        # 加载用户的所有待办事项
        todos = self.load_todos(user_identifier)
        
        # 查找匹配的待办事项
        for i, todo in enumerate(todos):
            if todo["id"] == todo_id:
                # 更新待办事项信息
                todos[i].update(todo_data)
                updated_todo = todos[i]
                
                # 保存更新后的待办事项列表
                success = self.save_todos(user_identifier, todos)
                
                if success:
                    # 记录更新成功日志
                    username = user_identifier
                    if self.auth:
                        valid, username = self.auth.validate_session(user_identifier)
                        if not valid:
                            username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
                    
                    if self.logger:
                        self.logger.log("info", f"用户 {username} 更新了待办事项：{todo.get('title')}", username)
                    return success, updated_todo
                else:
                    # 记录更新失败日志
                    username = user_identifier
                    if self.auth:
                        valid, username = self.auth.validate_session(user_identifier)
                        if not valid:
                            username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
                    
                    if self.logger:
                        self.logger.log("error", f"用户 {username} 更新待办事项失败：{todo.get('title')}", username)
                    return success, None
        
        # 未找到指定ID的待办事项
        username = user_identifier
        if self.auth:
            valid, username = self.auth.validate_session(user_identifier)
            if not valid:
                username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
        
        if self.logger:
            self.logger.log("warning", f"用户 {username} 更新待办事项失败：找不到待办事项ID {todo_id}", username)
        return False, None
    
    def complete_todo(self, user_identifier, todo_id):
        """标记待办事项为已完成
        
        将指定ID的待办事项状态更新为"completed"。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            todo_id (str): 待办事项的唯一ID
            
        Returns:
            bool: 操作成功返回True，失败返回False
        """
        # 调用update_todo方法更新状态
        success, _ = self.update_todo(user_identifier, todo_id, {"status": "completed"})
        return success
    
    def delete_todo(self, user_identifier, todo_id):
        """删除待办事项
        
        删除指定ID的待办事项。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            todo_id (str): 待办事项的唯一ID
            
        Returns:
            bool: 删除成功返回True，失败返回False
        """
        # 加载用户的所有待办事项
        todos = self.load_todos(user_identifier)
        
        # 查找待办事项标题（用于日志）
        todo_title = ""
        for todo in todos:
            if todo["id"] == todo_id:
                todo_title = todo.get("title", "未知待办事项")
                break
        
        # 过滤掉要删除的待办事项
        filtered_todos = [todo for todo in todos if todo["id"] != todo_id]
        
        # 保存更新后的待办事项列表
        success = self.save_todos(user_identifier, filtered_todos)
        
        if success:
            # 记录删除成功日志
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("info", f"用户 {username} 删除了待办事项：{todo_title}", username)
        else:
            # 记录删除失败日志
            username = user_identifier
            if self.auth:
                valid, username = self.auth.validate_session(user_identifier)
                if not valid:
                    username = user_identifier.split("_")[0] if "_" in user_identifier else user_identifier
            
            if self.logger:
                self.logger.log("error", f"用户 {username} 删除待办事项失败：{todo_title}", username)
        
        return success
    
    def get_todos_by_status(self, user_identifier, status):
        """根据状态获取待办事项
        
        从用户的待办事项列表中筛选出指定状态的待办事项。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            status (str): 待办事项状态，如"pending"或"completed"
            
        Returns:
            list: 指定状态的待办事项列表
        """
        todos = self.load_todos(user_identifier)
        return [todo for todo in todos if todo.get("status") == status]
    
    def get_todos_by_priority(self, user_identifier, priority):
        """根据优先级获取待办事项
        
        从用户的待办事项列表中筛选出指定优先级的待办事项。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            priority (str): 待办事项优先级，如"high"、"medium"或"low"
            
        Returns:
            list: 指定优先级的待办事项列表
        """
        todos = self.load_todos(user_identifier)
        return [todo for todo in todos if todo.get("priority") == priority]
    
    def search_todos(self, user_identifier, keyword):
        """根据关键字搜索待办事项
        
        从用户的待办事项列表中搜索包含关键字的待办事项，搜索范围包括标题和描述。
        
        Args:
            user_identifier (str): 用户标识符，可以是session_id或用户名
            keyword (str): 搜索关键字
            
        Returns:
            list: 搜索结果列表，包含所有匹配的待办事项
        """
        if not keyword:
            return self.load_todos(user_identifier)
        
        todos = self.load_todos(user_identifier)
        keyword = keyword.lower()
        result = []
        
        for todo in todos:
            title = todo.get("title", "").lower()
            description = todo.get("description", "").lower()
            
            if keyword in title or keyword in description:
                result.append(todo)
        
        return result
