#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
服务器主文件

初始化Flask应用，配置CORS和JWT，注册API资源。
"""

from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_restful import Api
import os

# 添加项目根目录到Python路径
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入配置
from config.config import config_manager


class Server:
    """服务器类
    
    负责初始化和管理Flask应用、API资源和服务依赖。
    """
    
    def __init__(self):
        """初始化服务器
        
        创建Flask应用，配置CORS和JWT，初始化存储、仓储和服务层，注册API资源。
        """
        # 创建Flask应用
        self.app = Flask(__name__)
        
        # 配置CORS，允许所有来源访问
        CORS(self.app, resources={r"/*": {"origins": "*"}})
        
        # 配置JWT
        self.app.config['JWT_SECRET_KEY'] = config_manager.jwt_secret_key
        self.app.config['JWT_ACCESS_TOKEN_EXPIRES'] = config_manager.jwt_expiration_hours * 3600
        self.app.config['JWT_REFRESH_TOKEN_EXPIRES'] = config_manager.jwt_expiration_hours * 3600 * 7  # 刷新令牌有效期7天
        self.app.config['JWT_TOKEN_LOCATION'] = ['headers']  # 仅允许从headers获取令牌
        self.app.config['JWT_COOKIE_CSRF_PROTECT'] = True  # 启用CSRF保护
        self.jwt = JWTManager(self.app)
        
        # 创建API
        self.api = Api(self.app)
        
        # 初始化存储层
        self._init_storage()
        
        # 初始化仓储层
        self._init_repositories()
        
        # 初始化服务层
        self._init_services()
        
        # 注册API资源
        self._register_resources()
        
        # 初始化并启动备份管理器
        from server.utils.backup_manager import backup_manager
        backup_manager.start_auto_backup()
        
        # 添加健康检查端点
        @self.app.route('/api/health')
        @self.app.route('/api/v1/health')
        def health_check():
            return {'status': 'ok', 'message': 'Server is running'}
        
        # 添加全局错误处理
        @self.app.errorhandler(Exception)
        def handle_general_exception(e):
            """处理所有未捕获的异常
            
            Args:
                e: 异常对象
                
            Returns:
                dict: 错误响应
            """
            from server.utils.response_formatter import format_error_response
            import traceback
            traceback.print_exc()  # 打印异常堆栈信息到日志
            return format_error_response(str(e), '服务器内部错误', 500)
        
        @self.app.errorhandler(400)
        def handle_bad_request(e):
            """处理400错误
            
            Args:
                e: 异常对象
                
            Returns:
                dict: 错误响应
            """
            from server.utils.response_formatter import format_error_response
            return format_error_response('请求参数错误', '请求失败', 400)
        
        @self.app.errorhandler(404)
        def handle_not_found(e):
            """处理404错误
            
            Args:
                e: 异常对象
                
            Returns:
                dict: 错误响应
            """
            from server.utils.response_formatter import format_error_response
            return format_error_response('资源不存在', '请求失败', 404)
        
        @self.app.errorhandler(405)
        def handle_method_not_allowed(e):
            """处理405错误
            
            Args:
                e: 异常对象
                
            Returns:
                dict: 错误响应
            """
            from server.utils.response_formatter import format_error_response
            return format_error_response('请求方法不允许', '请求失败', 405)
        
        @self.app.errorhandler(429)
        def handle_too_many_requests(e):
            """处理429错误
            
            Args:
                e: 异常对象
                
            Returns:
                dict: 错误响应
            """
            from server.utils.response_formatter import format_error_response
            return format_error_response('请求过于频繁，请稍后重试', '请求失败', 429)
    
    def _init_storage(self):
        """初始化存储层
        
        创建各类型数据的存储实例。
        """
        from server.data.storage.conversation_storage import ConversationStorage
        from server.data.storage.schedule_storage import ScheduleStorage
        from server.data.storage.todo_storage import TodoStorage
        from server.data.storage.user_storage import UserStorage
        
        self.conversation_storage = ConversationStorage()
        self.schedule_storage = ScheduleStorage()
        self.todo_storage = TodoStorage()
        self.user_storage = UserStorage()
    
    def _init_repositories(self):
        """初始化仓储层
        
        创建各类型数据的仓储实例，依赖于存储层实例。
        """
        from server.data.repositories.conversation_repository import ConversationRepository
        from server.data.repositories.schedule_repository import ScheduleRepository
        from server.data.repositories.todo_repository import TodoRepository
        from server.data.repositories.user_repository import UserRepository
        
        self.conversation_repo = ConversationRepository(self.conversation_storage)
        self.schedule_repo = ScheduleRepository(self.schedule_storage)
        self.todo_repo = TodoRepository(self.todo_storage)
        self.user_repo = UserRepository(self.user_storage)
    
    def _init_services(self):
        """初始化服务层
        
        创建各类型业务的服务实例，依赖于仓储层实例。
        """
        from server.services.conversation_service import ConversationService
        from server.services.chat_service import ChatService
        from server.services.schedule_service import ScheduleService
        from server.services.todo_service import TodoService
        from server.services.user_service import UserService
        
        self.conversation_service = ConversationService(self.conversation_repo)
        self.chat_service = ChatService(self.conversation_service)
        self.schedule_service = ScheduleService(self.schedule_repo)
        self.todo_service = TodoService(self.todo_repo)
        self.user_service = UserService(self.user_repo)
    
    def _register_resources(self):
        """注册API资源
        
        将各API资源注册到Flask-RESTful的Api实例中。
        """
        from server.api.chat_resource import ChatResource
        from server.api.conversation_resource import ConversationResource
        from server.api.schedule_resource import ScheduleResource
        from server.api.todo_resource import TodoResource
        from server.api.user_resource import UserResource
        
        self.api.add_resource(
            ChatResource, 
            '/api/v1/chat', 
            resource_class_kwargs={'chat_service': self.chat_service}
        )
        
        self.api.add_resource(
            ConversationResource, 
            '/api/v1/conversations', 
            '/api/v1/conversations/<string:conversation_id>',
            resource_class_kwargs={'conversation_service': self.conversation_service}
        )
        
        self.api.add_resource(
            ScheduleResource, 
            '/api/v1/schedules', 
            '/api/v1/schedules/<string:schedule_id>',
            resource_class_kwargs={'schedule_service': self.schedule_service}
        )
        
        self.api.add_resource(
            TodoResource, 
            '/api/v1/todos', 
            '/api/v1/todos/<string:todo_id>',
            resource_class_kwargs={'todo_service': self.todo_service}
        )
        
        self.api.add_resource(
            UserResource, 
            '/api/v1/users', 
            '/api/v1/users/<string:user_id>',
            resource_class_kwargs={'user_service': self.user_service}
        )
        
        # 注册认证资源
        from server.api.auth_resource import AuthResource
        self.api.add_resource(
            AuthResource, 
            '/api/v1/login',
            '/api/v1/register',
            '/api/v1/refresh',
            resource_class_kwargs={'user_service': self.user_service}
        )
    
    def run(self):
        """运行服务器
        
        启动Flask应用，监听指定的主机和端口。
        """
        self.app.run(
            host=config_manager.host,
            port=config_manager.port,
            debug=config_manager.debug
        )


if __name__ == '__main__':
    """程序入口
    
    创建并运行服务器实例。
    """
    server = Server()
    print(f"服务器启动中...")
    print(f"访问地址: http://{config_manager.host}:{config_manager.port}")
    print(f"内网穿透地址: http://{config_manager.internal_penetration_url}")
    server.run()
