# 项目结构文档

## 1. 项目概述

本项目是一个多功能应用，包含待办事项、日程安排和对话管理等功能。经过优化后，项目采用了模块化、分层架构，提高了代码的可维护性和可扩展性。

## 2. 项目结构

```
new_structure/
├── api/                  # API接口层
├── core/                 # 核心功能层
│   ├── dependency_injector.py  # 依赖注入容器
│   ├── dependency_registrar.py  # 依赖注册器
│   └── service_factory.py       # 服务工厂
├── data/                 # 数据层
│   ├── models/           # 数据模型
│   ├── repositories/     # 数据存储库
│   └── storage/          # 数据存储实现
├── docs/                 # 项目文档
├── logger/               # 日志系统
│   ├── advanced_logger.py      # 高级日志器
│   └── logger_config.py        # 日志配置
├── services/             # 业务服务层
│   ├── conversation_service.py # 对话服务
│   ├── schedule_service.py     # 日程服务
│   └── todo_service.py         # 待办事项服务
├── tests/                # 测试代码
├── ui/                   # 用户界面层
│   ├── chat/             # 聊天界面
│   ├── components/       # 通用组件
│   ├── schedule/         # 日程界面
│   └── todo/             # 待办事项界面
└── utils/                # 工具函数
    └── cache/            # 缓存实现
```

## 3. 核心模块说明

### 3.1 Core 核心模块

#### 3.1.1 dependency_injector.py
依赖注入容器，用于管理和注入依赖项，优化模块间的依赖关系。

**主要功能：**
- 注册依赖项
- 获取依赖项实例
- 支持单例模式

**使用示例：**
```python
from core.dependency_injector import register, inject

# 注册依赖项
register("my_service", MyService, singleton=True)

# 获取依赖项实例
my_service = inject("my_service")
```

#### 3.1.2 dependency_registrar.py
依赖注册器，用于注册所有必要的依赖项。

**主要功能：**
- 批量注册存储、存储库、日志等依赖项

**使用示例：**
```python
from core.dependency_registrar import register_dependencies

# 自动注册所有依赖项
register_dependencies()
```

#### 3.1.3 service_factory.py
服务工厂，用于统一管理和创建各种服务实例。

**主要功能：**
- 创建待办事项、日程安排、对话等服务实例
- 根据服务名称获取服务实例

**使用示例：**
```python
from core.service_factory import ServiceFactory

# 创建待办事项服务
 todo_service = ServiceFactory.create_todo_service()

# 根据服务名称获取服务
 service = ServiceFactory.get_service("todo")
```

### 3.2 Data 数据模块

#### 3.2.1 models/
数据模型，定义了应用程序中使用的数据结构。

#### 3.2.2 repositories/
数据存储库，提供对数据的高级访问接口。

#### 3.2.3 storage/
数据存储实现，负责数据的持久化和读取。

**主要功能：**
- 支持标准存储和优化存储（批处理、异步I/O）
- 提供存储工厂，统一管理存储实例

### 3.3 Logger 日志模块

#### 3.3.1 advanced_logger.py
高级日志器，支持详细错误信息、日志级别控制、日志文件滚动等功能。

**主要功能：**
- 多级别日志记录（DEBUG、INFO、WARNING、ERROR、CRITICAL）
- 异常跟踪
- 性能记录
- 用户操作记录

**使用示例：**
```python
from logger.advanced_logger import logger

# 记录不同级别的日志
logger.debug("调试信息")
logger.info("普通信息")
logger.warning("警告信息")
logger.error("错误信息")
logger.critical("严重错误信息")

# 记录异常
try:
    # 可能会抛出异常的代码
    pass
except Exception as e:
    logger.exception("发生异常", exc_info=e)
```

#### 3.3.2 logger_config.py
日志配置，定义了日志的格式、输出方式等。

### 3.4 Services 服务模块

#### 3.4.1 todo_service.py
待办事项服务，封装了待办事项的核心业务逻辑。

#### 3.4.2 schedule_service.py
日程安排服务，封装了日程安排的核心业务逻辑。

#### 3.4.3 conversation_service.py
对话服务，封装了对话的核心业务逻辑。

### 3.5 Utils 工具模块

#### 3.5.1 cache/
缓存实现，用于减少重复计算和文件读取，提高性能。

**主要功能：**
- 支持LRU（最近最少使用）缓存算法
- 提供缓存装饰器，方便在函数上使用缓存

**使用示例：**
```python
from utils.cache.cache_decorator import cache_result

# 使用缓存装饰器
@cache_result(cache_name="my_cache", max_size=100)
def expensive_function(x, y):
    # 执行耗时操作
    return x + y
```

## 4. 模块间依赖关系

项目采用了分层架构，各模块之间的依赖关系清晰：

1. **UI层** 依赖 **Service层**
2. **Service层** 依赖 **Repository层**
3. **Repository层** 依赖 **Storage层**
4. 所有层都可以依赖 **Logger层** 和 **Utils层**

通过依赖注入容器，模块间的依赖关系变得更加松散，提高了代码的可维护性和可测试性。

## 5. 使用指南

### 5.1 初始化应用

```python
# 导入依赖注册器
from core.dependency_registrar import register_dependencies

# 注册所有依赖项
register_dependencies()
```

### 5.2 创建服务实例

```python
from core.service_factory import ServiceFactory

# 创建待办事项服务
todo_service = ServiceFactory.create_todo_service()

# 创建日程安排服务
schedule_service = ServiceFactory.create_schedule_service()

# 创建对话服务
conversation_service = ServiceFactory.create_conversation_service()
```

### 5.3 使用服务

```python
# 创建待办事项
result = todo_service.create_todo(
    title="完成项目文档",
    description="编写项目的详细文档",
    priority="high",
    due_date="2023-12-31"
)

# 获取所有待办事项
todos = todo_service.get_all_todos()

# 创建日程安排
result = schedule_service.create_schedule(
    title="团队会议",
    start_time="2023-12-01T10:00:00",
    end_time="2023-12-01T11:00:00",
    location="会议室A"
)

# 获取未来7天的日程安排
upcoming = schedule_service.get_upcoming_schedule(days=7)
```

### 5.4 使用日志系统

```python
from logger.advanced_logger import logger

# 记录日志
logger.info("应用程序启动")

# 记录异常
try:
    # 可能会抛出异常的代码
    pass
except Exception as e:
    logger.exception("发生异常", exc_info=e)
```

### 5.5 使用缓存

```python
from utils.cache.cache_decorator import cache_result

# 使用缓存装饰器
@cache_result(cache_name="expensive_function_cache", max_size=100, ttl=3600)
def expensive_function(x, y):
    # 执行耗时操作
    return x + y
```

## 6. 迁移指南

### 6.1 从旧结构迁移到新结构

1. **复制数据文件**：将旧结构中的数据文件（如todo_default.json、schedule_default.json等）复制到新结构的data目录下。

2. **更新导入路径**：将旧代码中的导入路径更新为新的路径。

3. **使用新的服务接口**：将直接调用存储层的代码改为调用服务层的接口。

4. **配置依赖注入**：在应用启动时注册所有依赖项。

### 6.2 示例迁移

**旧代码：**
```python
from data.todo_storage import TodoStorage

# 创建存储实例
storage = TodoStorage()

# 直接调用存储层方法
todos = storage.get_all()
```

**新代码：**
```python
from core.service_factory import ServiceFactory

# 创建服务实例
todo_service = ServiceFactory.create_todo_service()

# 调用服务层方法
todos = todo_service.get_all_todos()
```

## 7. 性能优化

### 7.1 数据存储优化

- 使用OptimizedStorage类，支持批处理操作和异步I/O
- 通过内存缓存和定时刷新减少频繁文件写入

### 7.2 缓存优化

- 使用LRU缓存算法，减少重复计算和文件读取
- 提供缓存装饰器，方便在函数上使用缓存

### 7.3 日志系统优化

- 使用高级日志器，支持多级别日志记录
- 日志文件自动滚动，避免日志文件过大

## 8. 测试

项目的测试代码位于tests目录下，使用pytest框架进行测试。

**运行测试：**
```bash
pytest tests/
```

## 9. 总结

经过优化后，项目采用了模块化、分层架构，提高了代码的可维护性和可扩展性。主要优化点包括：

1. **模块化拆分**：将大型模块拆分为更小的、功能单一的模块
2. **分层架构**：明确区分UI层、Service层、Repository层和Storage层
3. **依赖注入**：使用依赖注入容器管理模块间的依赖关系
4. **性能优化**：使用缓存、优化存储等方式提高性能
5. **日志系统**：提供详细的日志记录，便于定位问题

这些优化措施使得代码更加清晰、易于维护，同时提高了应用程序的性能和可靠性。