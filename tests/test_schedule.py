import json
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from deepseek_api import DeepSeekAPI
from user_auth import UserAuth

# 测试日程解析功能
def test_schedule_parse():
    print("测试日程解析功能...")
    
    # 初始化API（会自动从config.py读取API_KEY）
    api = DeepSeekAPI()
    
    # 测试用例
    test_cases = [
        "明天下午3点到5点有一个项目会议，地点在会议室A",
        "下周一早上10点有一个团队周会",
        "本周三下午2点在星巴克和客户见面，讨论产品方案",
        "明天上午9点到10点进行代码评审"
    ]
    
    for i, test_input in enumerate(test_cases):
        print(f"\n测试用例 {i+1}: {test_input}")
        schedule_data = api.parse_schedule(test_input)
        print(f"解析结果: {json.dumps(schedule_data, ensure_ascii=False, indent=2)}")

# 测试日程保存功能
def test_schedule_save():
    print("\n\n测试日程保存功能...")
    
    # 初始化用户认证
    user_auth = UserAuth()
    
    # 测试用户（假设已存在）
    username = "test"
    
    # 测试日程数据
    test_schedule = {
        "title": "测试日程",
        "description": "这是一个测试日程",
        "start_time": "2025-12-15T14:00:00",
        "end_time": "2025-12-15T15:00:00",
        "location": "测试地点"
    }
    
    # 创建日程
    success, schedule = user_auth.create_schedule(username, test_schedule)
    if success:
        print(f"日程创建成功: {json.dumps(schedule, ensure_ascii=False, indent=2)}")
        
        # 加载所有日程
        schedules = user_auth.load_schedules(username)
        print(f"\n用户所有日程 ({len(schedules)} 个):")
        for s in schedules:
            print(f"- {s['title']} ({s['start_time']})")
        
        # 删除测试日程
        if user_auth.delete_schedule(username, schedule['id']):
            print(f"\n测试日程删除成功")
            schedules = user_auth.load_schedules(username)
            print(f"删除后剩余日程数: {len(schedules)}")
    else:
        print("日程创建失败")

if __name__ == "__main__":
    test_schedule_parse()
    test_schedule_save()
