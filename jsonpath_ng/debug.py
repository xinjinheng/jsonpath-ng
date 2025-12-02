import logging
import time
import functools
from typing import List, Dict, Any, Optional


class DebugController:
    """
    调试控制器，用于管理调试模式、记录解析过程和性能统计
    """
    
    def __init__(self):
        """
        初始化调试控制器
        """
        self.debug_mode = False
        self.performance_stats = []
        self.parsing_steps = []
        
        # 设置日志
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.DEBUG)
        
        # 创建控制台处理程序
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.DEBUG)
        
        # 设置日志格式
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        console_handler.setFormatter(formatter)
        
        # 添加处理程序到日志
        self.logger.addHandler(console_handler)
    
    def enable_debug_mode(self):
        """
        启用调试模式
        """
        self.debug_mode = True
        self.logger.info("调试模式已启用")
    
    def disable_debug_mode(self):
        """
        禁用调试模式
        """
        self.debug_mode = False
        self.logger.info("调试模式已禁用")
    
    def is_debug_enabled(self) -> bool:
        """
        检查是否启用了调试模式
        
        :return: 如果启用了调试模式则返回True，否则返回False
        """
        return self.debug_mode
    
    def log_parsing_step(self, step: str, path: str = None, value: Any = None):
        """
        记录解析步骤
        
        :param step: 步骤描述
        :param path: 当前解析路径
        :param value: 当前解析值
        """
        if self.debug_mode:
            step_info = {
                'timestamp': time.time(),
                'step': step,
                'path': path,
                'value': value
            }
            self.parsing_steps.append(step_info)
            
            # 格式化日志消息
            log_message = f"解析步骤: {step}"
            if path:
                log_message += f", 路径: {path}"
            if value is not None:
                log_message += f", 值: {value}"
            
            self.logger.debug(log_message)
    
    def clear_parsing_steps(self):
        """
        清除所有解析步骤记录
        """
        self.parsing_steps.clear()
    
    def get_parsing_steps(self) -> List[Dict[str, Any]]:
        """
        获取所有解析步骤记录
        
        :return: 解析步骤记录列表
        """
        return self.parsing_steps
    
    def start_performance_tracking(self, operation_name: str):
        """
        开始性能跟踪
        
        :param operation_name: 操作名称
        """
        if self.debug_mode:
            start_time = time.time()
            self.performance_stats.append({
                'operation_name': operation_name,
                'start_time': start_time,
                'end_time': None,
                'duration': None
            })
            
            self.logger.debug(f"开始性能跟踪: {operation_name}")
    
    def end_performance_tracking(self, operation_name: str):
        """
        结束性能跟踪
        
        :param operation_name: 操作名称
        """
        if self.debug_mode:
            end_time = time.time()
            
            # 找到对应的性能跟踪记录
            for stat in self.performance_stats:
                if stat['operation_name'] == operation_name and stat['end_time'] is None:
                    stat['end_time'] = end_time
                    stat['duration'] = end_time - stat['start_time']
                    
                    self.logger.debug(f"结束性能跟踪: {operation_name}, 持续时间: {stat['duration']:.6f} 秒")
                    break
    
    def clear_performance_stats(self):
        """
        清除所有性能统计记录
        """
        self.performance_stats.clear()
    
    def get_performance_stats(self) -> List[Dict[str, Any]]:
        """
        获取所有性能统计记录
        
        :return: 性能统计记录列表
        """
        return self.performance_stats
    
    def print_parsing_steps(self):
        """
        打印解析步骤
        """
        if self.parsing_steps:
            print("\n解析步骤详情:")
            for i, step in enumerate(self.parsing_steps, 1):
                print(f"{i}. 时间: {time.strftime('%H:%M:%S', time.localtime(step['timestamp']))}")
                print(f"   步骤: {step['step']}")
                if step['path']:
                    print(f"   路径: {step['path']}")
                if step['value'] is not None:
                    print(f"   值: {step['value']}")
                print()
        else:
            print("没有解析步骤记录")
    
    def print_performance_stats(self):
        """
        打印性能统计
        """
        if self.performance_stats:
            print("\n性能统计:")
            for stat in self.performance_stats:
                print(f"操作: {stat['operation_name']}")
                print(f"开始时间: {time.strftime('%H:%M:%S', time.localtime(stat['start_time']))}")
                if stat['end_time']:
                    print(f"结束时间: {time.strftime('%H:%M:%S', time.localtime(stat['end_time']))}")
                    print(f"持续时间: {stat['duration']:.6f} 秒")
                else:
                    print(f"状态: 进行中")
                print()
        else:
            print("没有性能统计记录")


# 创建全局调试控制器实例
global_debug_controller = DebugController()


# 调试装饰器，用于自动记录函数的性能和调用信息
def debug_decorator(operation_name: Optional[str] = None):
    """
    调试装饰器，用于自动记录函数的性能和调用信息
    
    :param operation_name: 操作名称，如果未提供则使用函数名
    :return: 装饰后的函数
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # 获取操作名称
            op_name = operation_name or func.__name__
            
            # 记录函数调用
            if global_debug_controller.is_debug_enabled():
                global_debug_controller.log_parsing_step(
                    f"调用函数: {func.__name__}",
                    value=f"参数: {args}, {kwargs}"
                )
            
            # 开始性能跟踪
            global_debug_controller.start_performance_tracking(op_name)
            
            try:
                # 执行函数
                result = func(*args, **kwargs)
                
                # 记录函数返回
                if global_debug_controller.is_debug_enabled():
                    global_debug_controller.log_parsing_step(
                        f"函数返回: {func.__name__}",
                        value=f"结果: {result}"
                    )
                
                return result
            except Exception as e:
                # 记录函数异常
                if global_debug_controller.is_debug_enabled():
                    global_debug_controller.log_parsing_step(
                        f"函数异常: {func.__name__}",
                        value=f"异常: {str(e)}"
                    )
                
                raise e
            finally:
                # 结束性能跟踪
                global_debug_controller.end_performance_tracking(op_name)
        
        return wrapper
    
    return decorator
