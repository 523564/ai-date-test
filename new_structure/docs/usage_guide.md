# 使用指南

## 1. 项目简介

本项目是一个多功能应用，包含待办事项、日程安排和对话管理等功能。经过优化后，项目采用了模块化、分层架构，提高了代码的可维护性和可扩展性。

## 2. 安装与配置

### 2.1 安装依赖

```bash
# 进入项目目录
cd new_structure

# 安装依赖
pip install -r requirements.txt
```

### 2.2 配置文件

项目的配置文件位于 `config` 目录下，您可以根据需要修改这些配置文件。

## 3. 快速开始

### 3.1 初始化应用

```python
# 导入必要的模块
from core.dependency_registrar import register_dependencies
from core.service_factory import ServiceFactory
from logger.advanced_logger import logger

# 注册所有依赖项
register_dependencies()

# 记录应用启动日志
logger.info("应用程序启动")
```

### 3.2 使用待办事项功能

```python
# 创建待办事项服务
todo_service = ServiceFactory.create_todo_service()

# 创建待办事项
result = todo_service.create_todo(
    title="完成项目文档",
    description="编写项目的详细文档",
    priority="high",
    due_date="2023-12-31"
)

if result["success"]:
    logger.info(f"待办事项创建成功: {result['todo']['title']}")
else:
    logger.error(f"待办事项创建失败: {result['message']}")

# 获取所有待办事项
todos_result = todo_service.get_all_todos()
if todos_result["success"]:
    logger.info(f"获取到 {len(todos_result['todos'])} 个待办事项")
    for todo in todos_result['todos']:
        print(f"- {todo['title']} ({todo['priority']})")

# 获取高优先级待办事项
high_priority_result = todo_service.get_high_priority_todos()
if high_priority_result["success"]:
    logger.info(f"获取到 {len(high_priority_result['todos'])} 个高优先级待办事项")

# 标记待办事项为已完成
todo_id = todos_result['todos'][0]['id']  # 假设获取第一个待办事项的ID
complete_result = todo_service.complete_todo(todo_id)
if complete_result["success"]:
    logger.info(f"待办事项 {todo_id} 已标记为已完成")
```

### 3.3 使用日程安排功能

```python
# 创建日程安排服务
schedule_service = ServiceFactory.create_schedule_service()

# 创建日程安排
result = schedule_service.create_schedule(
    title="团队会议",
    start_time="2023-12-01T10:00:00",
    end_time="2023-12-01T11:00:00",
    location="会议室A",
    description="讨论项目进度",
    attendees=["张三", "李四", "王五"],
    is_recurring=False
)

if result["success"]:
    logger.info(f"日程安排创建成功: {result['schedule']['title']}")
else:
    logger.error(f"日程安排创建失败: {result['message']}")

# 获取所有日程安排
schedules_result = schedule_service.get_all_schedules()
if schedules_result["success"]:
    logger.info(f"获取到 {len(schedules_result['schedules'])} 个日程安排")

# 获取未来7天的日程安排
upcoming_result = schedule_service.get_upcoming_schedule(days=7)
if upcoming_result["success"]:
    logger.info(f"获取到未来7天的 {len(upcoming_result['schedules'])} 个日程安排")
    for schedule in upcoming_result['schedules']:
        print(f"- {schedule['title']} ({schedule['start_time']} - {schedule['end_time']})")
```

### 3.4 使用对话功能

```python
# 创建对话服务
conversation_service = ServiceFactory.create_conversation_service()

# 创建对话
result = conversation_service.create_conversation(
    title="与客户的讨论",
    messages=[
        {"sender": "用户", "content": "您好，我想咨询一下产品信息", "timestamp": "2023-11-20T09:00:00"},
        {"sender": "客服", "content": "您好，请问有什么可以帮助您的？", "timestamp": "2023-11-20T09:01:00"}
    ]
)

if result["success"]:
    logger.info(f"对话创建成功: {result['conversation']['title']}")
else:
    logger.error(f"对话创建失败: {result['message']}")

# 获取所有对话
conversations_result = conversation_service.get_all_conversations()
if conversations_result["success"]:
    logger.info(f"获取到 {len(conversations_result['conversations'])} 个对话")

# 获取最新对话
latest_result = conversation_service.get_latest_conversations(limit=5)
if latest_result["success"]:
    logger.info(f"获取到最新的 {len(latest_result['conversations'])} 个对话")
    for conversation in latest_result['conversations']:
        print(f"- {conversation['title']} (创建时间: {conversation['created_at']})")

# 向对话添加消息
conversation_id = conversations_result['conversations'][0]['id']  # 假设获取第一个对话的ID
add_message_result = conversation_service.add_message_to_conversation(
    conversation_id,
    {"sender": "用户", "content": "我想了解一下产品的价格", "timestamp": "2023-11-20T09:02:00"}
)

if add_message_result["success"]:
    logger.info(f"消息已添加到对话 {conversation_id}")
```

## 4. 日志系统使用

### 4.1 基本使用

```python
from logger.advanced_logger import logger

# 记录不同级别的日志
logger.debug("调试信息")
logger.info("普通信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.critical("严重错误信息")
```

### 4.2 记录异常

```python
try:
    # 可能会抛出异常的代码
    1 / 0
except Exception as e:
    logger.exception("发生异常", exc_info=e)
```

### 4.3 记录性能信息

```python
import time

start_time = time.time()

# 执行耗时操作
for i in range(1000000):
    pass

end_time = time.time()
logger.performance("耗时操作", duration=end_time - start_time)
```

### 4.4 记录用户操作

```python
logger.user_action("user123", "登录", "用户登录成功")
logger.user_action("user123", "创建待办事项", f"创建了待办事项: {todo_id}")
```

## 5. 缓存系统使用

### 5.1 使用缓存装饰器

```python
from utils.cache.cache_decorator import cache_result

# 使用缓存装饰器，缓存1小时
@cache_result(cache_name="expensive_function_cache", max_size=100, ttl=3600)
def expensive_function(x, y):
    """一个耗时的函数"""
    import time
    time.sleep(1)  # 模拟耗时操作
    return x + y

# 第一次调用会执行函数
result1 = expensive_function(10, 20)  # 耗时约1秒

# 第二次调用会使用缓存结果
result2 = expensive_function(10, 20)  # 几乎立即返回
```

### 5.2 直接使用缓存

```python
from utils.cache.cache_manager import get_cache

# 创建缓存
cache = get_cache("my_cache", cache_type="lru", max_size=50)

# 设置缓存
cache.set("key1", "value1")
cache.set("key2", "value2")

# 获取缓存
value1 = cache.get("key1")
print(f"key1: {value1}")

# 检查缓存是否存在
if cache.contains("key2"):
    print("key2 存在于缓存中")

# 删除缓存
cache.delete("key1")

# 清空缓存
cache.clear()
```

## 6. 依赖注入使用

### 6.1 注册依赖项

```python
from core.dependency_injector import register

# 注册普通依赖项
register("my_service", MyService)

# 注册单例依赖项
register("my_singleton_service", MySingletonService, singleton=True)
```

### 6.2 获取依赖项

```python
from core.dependency_injector import inject

# 获取依赖项实例
my_service = inject("my_service")

# 获取带参数的依赖项实例
my_service_with_params = inject("my_service", param1="value1", param2="value2")
```

### 6.3 批量注册依赖项

```python
from core.dependency_injector import get_injector

injector = get_injector()

# 批量注册模块的依赖项
injector.register_module("my_module", {
    "service1": Service1,
    "service2": Service2,
    "repository1": Repository1
})
```

## 7. 常见问题

### 7.1 如何修改日志级别？

您可以修改 `logger/logger_config.py` 文件中的日志级别配置：

```python
# 修改日志级别
logger_config["log_level"] = "DEBUG"  # 可选值: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### 7.2 如何修改缓存大小？

您可以在创建缓存时指定最大大小：

```python
from utils.cache.cache_manager import get_cache

# 创建缓存，设置最大大小为200
cache = get_cache("my_cache", max_size=200)
```

或者在使用缓存装饰器时指定：

```python
from utils.cache.cache_decorator import cache_result

@cache_result(cache_name="my_cache", max_size=200)
def my_function():
    pass
```

### 7.3 如何查看日志文件？

日志文件默认存储在 `logs/` 目录下，文件名格式为 `app_YYYY-MM-DD.log`。

### 7.4 如何处理数据存储异常？

```python
from logger.advanced_logger import logger

try:
    # 执行可能会抛出异常的操作
    todo_service.create_todo(title="测试待办事项")
except Exception as e:
    logger.exception("创建待办事项时发生异常", exc_info=e)
    # 处理异常
    print("创建待办事项失败，请稍后重试")
```

## 8. 总结

本指南介绍了如何使用优化后的项目，包括：

1. 待办事项功能的使用
2. 日程安排功能的使用
3. 对话功能的使用
4. 日志系统的使用
5. 缓存系统的使用
6. 依赖注入的使用

通过这些示例，您可以快速上手使用优化后的项目。如果您需要更详细的信息，请参考项目的其他文档。