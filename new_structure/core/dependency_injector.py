#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
依赖注入容器

管理和注入依赖项，优化模块间的依赖关系。
"""

class DependencyInjector:
    """依赖注入容器"""
    
    def __init__(self):
        """初始化依赖注入容器"""
        self._dependencies = {}  # 存储所有依赖项
    
    def register(self, name, dependency, singleton=True):
        """注册依赖项
        
        Args:
            name: 依赖项名称
            dependency: 依赖项（可以是类、函数或对象）
            singleton: 是否为单例模式
        """
        self._dependencies[name] = {
            "dependency": dependency,
            "singleton": singleton,
            "instance": None
        }
    
    def inject(self, name, **kwargs):
        """获取依赖项实例
        
        Args:
            name: 依赖项名称
            **kwargs: 实例化时的参数
        
        Returns:
            instance: 依赖项实例
        """
        if name not in self._dependencies:
            raise ValueError(f"依赖项 '{name}' 未注册")
        
        dep_info = self._dependencies[name]
        
        # 如果是单例模式且实例已存在，直接返回实例
        if dep_info["singleton"] and dep_info["instance"] is not None:
            return dep_info["instance"]
        
        # 创建实例
        if callable(dep_info["dependency"]):
            instance = dep_info["dependency"](**kwargs)
        else:
            instance = dep_info["dependency"]
        
        # 如果是单例模式，存储实例
        if dep_info["singleton"]:
            dep_info["instance"] = instance
        
        return instance
    
    def register_module(self, module_name, dependencies, singleton=True):
        """批量注册模块的依赖项
        
        Args:
            module_name: 模块名称
            dependencies: 依赖项字典 {"dep_name": dep_class}
            singleton: 是否为单例模式
        """
        for dep_name, dependency in dependencies.items():
            full_name = f"{module_name}.{dep_name}"
            self.register(full_name, dependency, singleton)
    
    def get_all_dependencies(self):
        """获取所有注册的依赖项
        
        Returns:
            dict: 所有依赖项
        """
        return self._dependencies

# 创建全局依赖注入容器实例
global_injector = DependencyInjector()

def get_injector():
    """获取全局依赖注入容器
    
    Returns:
        injector: 依赖注入容器实例
    """
    return global_injector

# 便捷函数：注册依赖项
def register(name, dependency, singleton=True):
    """注册依赖项
    
    Args:
        name: 依赖项名称
        dependency: 依赖项
        singleton: 是否为单例模式
    """
    get_injector().register(name, dependency, singleton)

# 便捷函数：注入依赖项
def inject(name, **kwargs):
    """获取依赖项实例
    
    Args:
        name: 依赖项名称
        **kwargs: 实例化时的参数
    
    Returns:
        instance: 依赖项实例
    """
    return get_injector().inject(name, **kwargs)