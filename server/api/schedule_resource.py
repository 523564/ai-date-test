#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日程资源类

处理与日程相关的HTTP请求，包括创建、查询、更新和删除日程。
"""

from flask_restful import Resource, reqparse
from flask_jwt_extended import jwt_required, get_jwt_identity
from server.utils.response_formatter import format_success_response, format_error_response


class ScheduleResource(Resource):
    """日程资源类
    
    处理日程相关的HTTP请求，依赖于ScheduleService实例。
    """
    
    def __init__(self, schedule_service):
        """初始化日程资源
        
        Args:
            schedule_service: ScheduleService实例
        """
        self.schedule_service = schedule_service
        self.parser = reqparse.RequestParser()
    
    @jwt_required()
    def get(self, schedule_id=None):
        """获取日程列表或单个日程详情
        
        GET /api/schedules - 获取用户的所有日程
        GET /api/schedules/<schedule_id> - 获取单个日程详情
        
        Args:
            schedule_id: 日程ID（可选）
            
        Returns:
            dict: 日程列表或单个日程详情
        """
        user_id = get_jwt_identity()
        
        if schedule_id:
            # 获取单个日程
            schedule = self.schedule_service.get_schedule(schedule_id, user_id)
            if not schedule:
                return format_error_response('日程不存在或无权限访问', '获取日程失败', 404)
            return format_success_response({'schedule': schedule}, '获取日程成功'), 200
        else:
            # 获取所有日程
            schedules = self.schedule_service.get_user_schedules(user_id)
            return format_success_response({'schedules': schedules}, '获取日程列表成功'), 200
    
    @jwt_required()
    def post(self):
        """创建新日程
        
        POST /api/schedules
        
        请求参数：
            title: 日程标题
            description: 日程描述（可选）
            start_time: 开始时间
            end_time: 结束时间
            location: 地点（可选）
            
        Returns:
            dict: 创建的日程信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=True, help='日程标题不能为空')
        self.parser.add_argument('title', type=str, required=True, min=1, max=100, help='日程标题长度必须在1-100个字符之间')
        self.parser.add_argument('description', type=str, required=False, max=500, help='日程描述长度不能超过500个字符')
        self.parser.add_argument('start_time', type=str, required=True, help='开始时间不能为空')
        self.parser.add_argument('start_time', type=str, required=True, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='开始时间格式不正确，应为ISO 8601格式')
        self.parser.add_argument('end_time', type=str, required=True, help='结束时间不能为空')
        self.parser.add_argument('end_time', type=str, required=True, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='结束时间格式不正确，应为ISO 8601格式')
        self.parser.add_argument('location', type=str, required=False, max=100, help='地点长度不能超过100个字符')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        try:
            schedule = self.schedule_service.create_schedule(args, user_id)
            return format_success_response({'schedule': schedule}, '创建日程成功'), 201
        except ValueError as e:
            return format_error_response(str(e), '创建日程失败', 400)
        except Exception as e:
            return format_error_response('内部服务器错误', '创建日程失败', 500)
    
    @jwt_required()
    def put(self, schedule_id):
        """更新日程
        
        PUT /api/schedules/<schedule_id>
        
        请求参数：
            title: 日程标题（可选）
            description: 日程描述（可选）
            start_time: 开始时间（可选）
            end_time: 结束时间（可选）
            location: 地点（可选）
            
        Returns:
            dict: 更新后的日程信息
        """
        # 重置解析器，避免重复添加参数
        self.parser = reqparse.RequestParser()
        self.parser.add_argument('title', type=str, required=False, min=1, max=100, help='日程标题长度必须在1-100个字符之间')
        self.parser.add_argument('description', type=str, required=False, max=500, help='日程描述长度不能超过500个字符')
        self.parser.add_argument('start_time', type=str, required=False, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='开始时间格式不正确，应为ISO 8601格式')
        self.parser.add_argument('end_time', type=str, required=False, regex='^\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}(:\\d{2})?(\\.\\d+)?Z?$', help='结束时间格式不正确，应为ISO 8601格式')
        self.parser.add_argument('location', type=str, required=False, max=100, help='地点长度不能超过100个字符')
        
        args = self.parser.parse_args()
        user_id = get_jwt_identity()
        
        # 移除空值
        schedule_data = {k: v for k, v in args.items() if v is not None}
        
        if not schedule_data:
            return format_error_response('至少需要提供一个更新字段', '更新日程失败', 400)
        
        updated_schedule = self.schedule_service.update_schedule(schedule_id, schedule_data, user_id)
        
        if not updated_schedule:
            return format_error_response('日程不存在或无权限访问', '更新日程失败', 404)
        
        return format_success_response({'schedule': updated_schedule}, '更新日程成功'), 200
    
    @jwt_required()
    def delete(self, schedule_id):
        """删除日程
        
        DELETE /api/schedules/<schedule_id>
        
        Returns:
            dict: 删除结果
        """
        user_id = get_jwt_identity()
        
        success = self.schedule_service.delete_schedule(schedule_id, user_id)
        if not success:
            return format_error_response('日程不存在或无权限访问', '删除日程失败', 404)
        
        return format_success_response(None, '日程删除成功'), 200
