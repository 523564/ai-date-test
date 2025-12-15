"""配置管理模块

该模块包含应用程序的所有配置项和配置管理类。
主要功能：
1. 集中管理所有可配置参数
2. 提供配置的默认值
3. 支持运行时动态修改配置
4. 提供统一的配置访问接口

使用说明：
- 直接修改配置项时需要重启应用
- 运行时修改配置使用config_manager实例
- 敏感配置项优先从环境变量读取，确保安全性
"""

import os
from dotenv import load_dotenv

# 加载.env文件中的环境变量（如果存在）
load_dotenv()

# ==================== 可直接修改的配置项 ====================
# DeepSeek API密钥，优先从环境变量读取，默认值仅用于开发测试
# 注意：请勿将真实密钥提交到版本控制系统
API_KEY = os.getenv("DEEPSEEK_API_KEY", "")

# DeepSeek API接口地址，默认值适用于标准环境
# 如果您使用代理或私有部署，需要修改此地址
API_URL = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.com/v1/chat/completions")

# 默认使用的模型
# 可选值：
# - deepseek-chat：适用于一般对话场景
# - deepseek-coder：适用于代码生成和编程相关对话
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "deepseek-chat")

# 回复随机性控制参数（0-1之间的浮点数）
# 0：生成结果最确定，每次回复几乎相同
# 1：生成结果最随机，每次回复可能有较大差异
# 建议值：对话场景0.5-0.8，代码场景0.2-0.5
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.7"))

# 最大回复长度（单位：tokens）
# 限制AI生成的回复内容长度
# 注意：过大会增加API调用成本，过小可能导致回复不完整
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "512"))

# AI提示文段配置
# AI日程助手的系统提示
SCHEDULE_ASSISTANT_PROMPT = os.getenv("SCHEDULE_ASSISTANT_PROMPT", "你是一位专业的日程助手，请帮我整理并解析以下日程安排。请严格按照JSON格式输出，包含以下字段：title（日程标题）、description（日程描述）、start_time（ISO格式的开始时间）、end_time（ISO格式的结束时间）、location（地点）。如果某些字段信息不明确，可以不包含该字段。请确保JSON格式正确，不要包含其他任何解释性文字。")

# AI待办事项提取专家的系统提示
TODO_ASSISTANT_PROMPT = os.getenv("TODO_ASSISTANT_PROMPT", "你是一位待办事项提取专家，请帮我从用户的输入中提取出具体的待办事项。请严格按照JSON格式输出，包含以下字段：title（待办事项标题）、description（待办事项描述）、due_date（ISO格式的截止日期）、priority（优先级，可选值：high、medium、low）。如果某些字段信息不明确，可以不包含该字段。请确保JSON格式正确，不要包含其他任何解释性文字。")

# ==================== 服务器配置 ====================
# 服务器端口
PORT = int(os.getenv("PORT", "5000"))

# 服务器主机
HOST = os.getenv("HOST", "0.0.0.0")

# 调试模式
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# 内网穿透地址
INTERNAL_PENETRATION_URL = os.getenv("INTERNAL_PENETRATION_URL", "1ez175562nj85.vicp.fun:32542")

# JWT密钥，优先从环境变量读取，生产环境必须使用强密钥
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-this-in-production")

# JWT过期时间（小时）
JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

# ==================== 无需修改的常量 ====================
# 应用窗口标题
WINDOW_TITLE = "DeepSeek 对话窗口"

# 窗口初始大小（格式：宽度x高度）
WINDOW_SIZE = "900x700"

# 默认字体样式（字体名称，字号）
# 使用SimHei确保中文正常显示
FONT_STYLE = ("SimHei", 10)

# 消息显示颜色配置
COLOR_USER = "#2196F3"      # 用户消息颜色（蓝色）
COLOR_ASSISTANT = "#4CAF50"  # 助手消息颜色（绿色）


class ConfigManager:
    """配置管理类，用于动态管理和访问应用程序配置
    
    该类提供了配置的封装和访问接口，支持：
    1. 初始化时加载默认配置
    2. 提供getter/setter方法访问配置
    3. 支持运行时动态修改配置
    4. 保持配置的一致性和可访问性
    """
    
    def __init__(self):
        """初始化配置管理器
        
        从模块级配置项加载默认值，初始化所有配置属性
        """
        # API相关配置
        self.api_key = API_KEY         # DeepSeek API密钥
        self.api_url = API_URL         # DeepSeek API接口地址
        self.default_model = DEFAULT_MODEL  # 默认使用的模型
        
        # 模型参数配置
        self.temperature = TEMPERATURE  # 回复随机性
        self.max_tokens = MAX_TOKENS    # 最大回复长度
        
        # AI提示配置
        self.schedule_assistant_prompt = SCHEDULE_ASSISTANT_PROMPT  # 日程助手提示
        self.todo_assistant_prompt = TODO_ASSISTANT_PROMPT  # 待办助手提示
        
        # 界面相关配置
        self.window_title = WINDOW_TITLE  # 窗口标题
        self.window_size = WINDOW_SIZE    # 窗口大小
        self.font_style = FONT_STYLE      # 字体样式
        self.color_user = COLOR_USER      # 用户消息颜色
        self.color_assistant = COLOR_ASSISTANT  # 助手消息颜色
        
        # 服务器相关配置
        self.port = PORT                  # 服务器端口
        self.host = HOST                  # 服务器主机
        self.debug = DEBUG                # 调试模式
        self.internal_penetration_url = INTERNAL_PENETRATION_URL  # 内网穿透地址
        self.jwt_secret_key = JWT_SECRET_KEY  # JWT密钥
        self.jwt_expiration_hours = JWT_EXPIRATION_HOURS  # JWT过期时间（小时）
    
    def get_api_key(self):
        """获取API密钥
        
        Returns:
            str: 当前配置的DeepSeek API密钥
        """
        return self.api_key
    
    def set_api_key(self, value):
        """设置API密钥
        
        Args:
            value (str): 新的DeepSeek API密钥
        """
        self.api_key = value
    
    def get_api_url(self):
        """获取API接口地址
        
        Returns:
            str: 当前配置的DeepSeek API接口地址
        """
        return self.api_url
    
    def set_api_url(self, value):
        """设置API接口地址
        
        Args:
            value (str): 新的DeepSeek API接口地址
        """
        self.api_url = value
    
    def get_default_model(self):
        """获取默认模型
        
        Returns:
            str: 当前配置的默认模型名称
        """
        return self.default_model
    
    def set_default_model(self, value):
        """设置默认模型
        
        Args:
            value (str): 新的默认模型名称
        """
        self.default_model = value
    
    def get_temperature(self):
        """获取温度参数
        
        Returns:
            float: 当前配置的温度参数值（0-1之间）
        """
        return self.temperature
    
    def set_temperature(self, value):
        """设置温度参数
        
        Args:
            value (float): 新的温度参数值（0-1之间）
        """
        self.temperature = value
    
    def get_max_tokens(self):
        """获取最大令牌数
        
        Returns:
            int: 当前配置的最大令牌数
        """
        return self.max_tokens
    
    def set_max_tokens(self, value):
        """设置最大令牌数
        
        Args:
            value (int): 新的最大令牌数
        """
        self.max_tokens = value
    
    def get_schedule_assistant_prompt(self):
        """获取日程助手提示
        
        Returns:
            str: 当前配置的日程助手系统提示
        """
        return self.schedule_assistant_prompt
    
    def set_schedule_assistant_prompt(self, value):
        """设置日程助手提示
        
        Args:
            value (str): 新的日程助手系统提示
        """
        self.schedule_assistant_prompt = value
    
    def get_todo_assistant_prompt(self):
        """获取待办助手提示
        
        Returns:
            str: 当前配置的待办助手系统提示
        """
        return self.todo_assistant_prompt
    
    def set_todo_assistant_prompt(self, value):
        """设置待办助手提示
        
        Args:
            value (str): 新的待办助手系统提示
        """
        self.todo_assistant_prompt = value
        
    def get_port(self):
        """获取服务器端口
        
        Returns:
            int: 当前配置的服务器端口
        """
        return self.port
    
    def set_port(self, value):
        """设置服务器端口
        
        Args:
            value (int): 新的服务器端口
        """
        self.port = value
    
    def get_host(self):
        """获取服务器主机
        
        Returns:
            str: 当前配置的服务器主机
        """
        return self.host
    
    def set_host(self, value):
        """设置服务器主机
        
        Args:
            value (str): 新的服务器主机
        """
        self.host = value
    
    def get_debug(self):
        """获取调试模式
        
        Returns:
            bool: 当前配置的调试模式
        """
        return self.debug
    
    def set_debug(self, value):
        """设置调试模式
        
        Args:
            value (bool): 新的调试模式
        """
        self.debug = value
    
    def get_jwt_secret_key(self):
        """获取JWT密钥
        
        Returns:
            str: 当前配置的JWT密钥
        """
        return self.jwt_secret_key
    
    def set_jwt_secret_key(self, value):
        """设置JWT密钥
        
        Args:
            value (str): 新的JWT密钥
        """
        self.jwt_secret_key = value
    
    def get_jwt_expiration_hours(self):
        """获取JWT过期时间
        
        Returns:
            int: 当前配置的JWT过期时间（小时）
        """
        return self.jwt_expiration_hours
    
    def set_jwt_expiration_hours(self, value):
        """设置JWT过期时间
        
        Args:
            value (int): 新的JWT过期时间（小时）
        """
        self.jwt_expiration_hours = value


# 创建全局配置管理器实例
# 应用程序中所有模块通过此实例访问和修改配置
# 示例：from config.config import config_manager
#       api_key = config_manager.get_api_key()
config_manager = ConfigManager()