import sys
import os
import unittest
from unittest.mock import MagicMock, patch

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 导入正确的类名
from schedule.schedule_data import ScheduleManager
from todo.todo_data import TodoManager
from auth.user_auth import UserAuth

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

class TestScheduleCoreFunctions(unittest.TestCase):
    """测试日程核心功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.auth = UserAuth()
        self.logger = MagicMock()
        self.schedule_manager = ScheduleManager(auth=self.auth, logger=self.logger)
    
    def test_search_method_exists(self):
        """测试搜索方法是否存在"""
        self.assertTrue(hasattr(self.schedule_manager, 'search_schedules'))
    
    def test_update_method_exists(self):
        """测试更新方法是否存在"""
        self.assertTrue(hasattr(self.schedule_manager, 'update_schedule'))

class TestTodoCoreFunctions(unittest.TestCase):
    """测试待办事项核心功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.auth = UserAuth()
        self.logger = MagicMock()
        self.todo_manager = TodoManager(auth=self.auth, logger=self.logger)
    
    def test_complete_method_exists(self):
        """测试标记完成方法是否存在"""
        self.assertTrue(hasattr(self.todo_manager, 'complete_todo'))

class TestErrorHandlingFunctions(unittest.TestCase):
    """测试错误处理功能"""
    
    def setUp(self):
        """设置测试环境"""
        self.auth = UserAuth()
        self.logger = MagicMock()
        self.schedule_manager = ScheduleManager(auth=self.auth, logger=self.logger)
    
    def test_load_schedules_empty(self):
        """测试加载空日程文件"""
        with patch('os.path.exists', return_value=False):
            schedules = self.schedule_manager.load_schedules("test_user")
            self.assertEqual(schedules, [])

if __name__ == '__main__':
    print("开始测试基本改进效果...")
    print("=" * 50)
    
    # 运行所有测试
    unittest.main(verbosity=2)
    
    print("=" * 50)
    print("测试完成！")