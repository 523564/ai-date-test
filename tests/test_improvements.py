import json
import sys
import os
import unittest
import datetime
from unittest.mock import MagicMock, patch

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入正确的类名
from schedule.schedule_data import ScheduleManager
from todo.todo_data import TodoManager
from auth.user_auth import UserAuth

class TestUIUXImprovements(unittest.TestCase):
    """测试UI/UX改进"""
    
    def test_schedule_manager_font_size(self):
        """验证schedule_manager.py中的字体大小已改为14px"""
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../schedule/schedule_manager.py'), 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查字体大小设置
        self.assertIn("font=ctk.CTkFont(size=14)", content)
        self.assertNotIn("font=ctk.CTkFont(size=27)", content)
    
    def test_todo_manager_font_size(self):
        """验证todo_manager.py中的字体大小已改为14px"""
        todo_file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'todo', 'todo_manager.py')
        if os.path.exists(todo_file_path):
            with open(todo_file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查字体大小设置
            self.assertIn("font=ctk.CTkFont(size=14)", content)
            self.assertNotIn("font=ctk.CTkFont(size=27)", content)
        else:
            # 如果文件不存在，跳过测试
            self.skipTest("todo_manager.py 文件不存在")

class TestScheduleImprovements(unittest.TestCase):
    """测试日程管理功能改进"""
    
    def setUp(self):
        """设置测试环境"""
        self.auth = UserAuth()
        self.logger = MagicMock()
        self.schedule_manager = ScheduleManager(auth=self.auth, logger=self.logger)
        
    def test_search_functionality(self):
        """测试日程搜索功能"""
        # 准备测试数据
        test_schedules = [
            {
                "id": "1",
                "title": "项目会议",
                "description": "讨论项目进展",
                "start_time": "2025-12-15T14:00:00",
                "end_time": "2025-12-15T15:00:00",
                "location": "会议室A",
                "created_at": datetime.datetime.now().isoformat()
            },
            {
                "id": "2",
                "title": "代码评审",
                "description": "评审项目代码",
                "start_time": "2025-12-16T10:00:00",
                "end_time": "2025-12-16T11:00:00",
                "location": "线上",
                "created_at": datetime.datetime.now().isoformat()
            }
        ]
        
        # 保存测试数据
        with patch.object(self.schedule_manager, 'save_schedules') as mock_save:
            self.schedule_manager.schedules = test_schedules
            
            # 测试搜索功能
            search_results = self.schedule_manager.search_schedules("项目")
            
            # 验证搜索结果
            self.assertEqual(len(search_results), 1)
            self.assertEqual(search_results[0]["title"], "项目会议")
    
    def test_edit_functionality(self):
        """测试日程编辑功能"""
        # 准备测试数据
        test_schedule = {
            "id": "1",
            "title": "原始会议",
            "description": "原始描述",
            "start_time": "2025-12-15T14:00:00",
            "end_time": "2025-12-15T15:00:00",
            "location": "原始地点",
            "created_at": datetime.datetime.now().isoformat()
        }
        
        # 保存测试数据
        with patch.object(self.schedule_manager, 'save_schedules') as mock_save:
            self.schedule_manager.schedules = [test_schedule]
            
            # 测试编辑功能
            update_data = {
                "title": "更新会议",
                "description": "更新描述",
                "location": "更新地点"
            }
            
            success = self.schedule_manager.update_schedule("1", update_data)
            
            # 验证编辑结果
            self.assertTrue(success)
            updated_schedule = self.schedule_manager.schedules[0]
            self.assertEqual(updated_schedule["title"], "更新会议")
            self.assertEqual(updated_schedule["description"], "更新描述")
            self.assertEqual(updated_schedule["location"], "更新地点")

class TestErrorHandling(unittest.TestCase):
    """测试错误处理功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.auth = UserAuth()
        self.logger = MagicMock()
        self.schedule_manager = ScheduleManager(auth=self.auth, logger=self.logger)
    
    def test_file_not_found_error(self):
        """测试文件不存在时的错误处理"""
        with patch('os.path.exists', return_value=False):
            with patch('builtins.open', side_effect=FileNotFoundError):
                # 测试加载日程时的错误处理
                schedules = self.schedule_manager.load_schedules()
                self.assertEqual(schedules, [])
    
    def test_invalid_json_error(self):
        """测试无效JSON格式时的错误处理"""
        with patch('os.path.exists', return_value=True):
            with patch('builtins.open', MagicMock()):
                with patch('json.load', side_effect=json.JSONDecodeError("Invalid JSON", "", 0)):
                    # 测试加载日程时的JSON解析错误处理
                    schedules = self.schedule_manager.load_schedules()
                    self.assertEqual(schedules, [])

class TestFunctionalitySplitting(unittest.TestCase):
    """测试功能拆分"""
    
    def test_schedule_manager_exists(self):
        """验证ScheduleManager类已从user_auth.py拆分出来"""
        # 检查文件是否存在
        schedule_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'schedule', 'schedule_data.py')
        self.assertTrue(os.path.exists(schedule_file))
    
    def test_todo_manager_exists(self):
        """验证TodoManager类已从user_auth.py拆分出来"""
        # 检查文件是否存在
        todo_file = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'todo', 'todo_data.py')
        self.assertTrue(os.path.exists(todo_file))
    
    def test_user_auth_imports(self):
        """验证user_auth.py是否正确导入了拆分后的管理器"""
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'auth', 'user_auth.py'), 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 验证导入语句
        self.assertIn("from schedule.schedule_data import ScheduleManager", content)
        self.assertIn("from todo.todo_data import TodoManager", content)

if __name__ == '__main__':
    print("开始测试改进效果...")
    print("=" * 50)
    
    # 运行所有测试
    unittest.main(verbosity=2)
    
    print("=" * 50)
    print("测试完成！")