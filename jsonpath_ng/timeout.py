import time
import threading
from functools import wraps
from jsonpath_ng.exceptions import NetworkTimeoutError


class TimeoutController:
    """
    超时控制器，用于为JSONPath操作设置超时时间
    """
    
    def __init__(self, timeout_seconds=10):
        """
        初始化超时控制器
        
        :param timeout_seconds: 超时时间（秒），默认为10秒
        """
        self.timeout_seconds = timeout_seconds
        self.result = None
        self.exception = None
        
    def _wrapper(self, func, args, kwargs):
        """
        包装函数，用于在单独的线程中执行目标函数
        """
        try:
            self.result = func(*args, **kwargs)
        except Exception as e:
            self.exception = e
    
    def execute(self, func, *args, **kwargs):
        """
        执行目标函数，并设置超时时间
        
        :param func: 目标函数
        :param args: 目标函数的位置参数
        :param kwargs: 目标函数的关键字参数
        :return: 目标函数的返回值
        :raises NetworkTimeoutError: 如果操作超时
        """
        # 创建并启动线程
        thread = threading.Thread(
            target=self._wrapper,
            args=(func, args, kwargs)
        )
        thread.start()
        
        # 等待线程完成或超时
        thread.join(self.timeout_seconds)
        
        # 检查线程是否仍在运行
        if thread.is_alive():
            # 操作超时
            raise NetworkTimeoutError(
                f"操作超时，超过 {self.timeout_seconds} 秒"
            )
        
        # 检查是否有异常发生
        if self.exception is not None:
            raise self.exception
        
        # 返回结果
        return self.result



def timeout_decorator(timeout_seconds=10):
    """
    超时装饰器，用于为函数添加超时功能
    
    :param timeout_seconds: 超时时间（秒），默认为10秒
    :return: 装饰后的函数
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            controller = TimeoutController(timeout_seconds)
            return controller.execute(func, *args, **kwargs)
        return wrapper
    return decorator


class RetryController:
    """
    重试控制器，用于为失败的操作提供重试机制
    """
    
    def __init__(self, max_retries=3, retry_interval=1):
        """
        初始化重试控制器
        
        :param max_retries: 最大重试次数，默认为3次
        :param retry_interval: 重试间隔时间（秒），默认为1秒
        """
        self.max_retries = max_retries
        self.retry_interval = retry_interval
    
    def execute(self, func, *args, **kwargs):
        """
        执行目标函数，并在失败时进行重试
        
        :param func: 目标函数
        :param args: 目标函数的位置参数
        :param kwargs: 目标函数的关键字参数
        :return: 目标函数的返回值
        :raises Exception: 如果所有重试都失败，则会抛出最后一次的异常
        """
        last_exception = None
        
        for attempt in range(self.max_retries + 1):
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                last_exception = e
                
                # 如果不是最后一次尝试，则等待重试间隔后继续
                if attempt < self.max_retries:
                    time.sleep(self.retry_interval)
                else:
                    # 最后一次尝试失败，抛出异常
                    raise last_exception


def retry_decorator(max_retries=3, retry_interval=1):
    """
    重试装饰器，用于为函数添加重试功能
    
    :param max_retries: 最大重试次数，默认为3次
    :param retry_interval: 重试间隔时间（秒），默认为1秒
    :return: 装饰后的函数
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            controller = RetryController(max_retries, retry_interval)
            return controller.execute(func, *args, **kwargs)
        return wrapper
    return decorator


# 组合超时和重试功能的装饰器
def timeout_retry_decorator(
    timeout_seconds=10,
    max_retries=3,
    retry_interval=1
):
    """
    组合超时和重试功能的装饰器
    
    :param timeout_seconds: 超时时间（秒），默认为10秒
    :param max_retries: 最大重试次数，默认为3次
    :param retry_interval: 重试间隔时间（秒），默认为1秒
    :return: 装饰后的函数
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            retry_controller = RetryController(max_retries, retry_interval)
            
            # 定义一个包装了超时功能的函数
            @timeout_decorator(timeout_seconds)
            def timeout_wrapper():
                return func(*args, **kwargs)
            
            # 执行带有重试功能的超时函数
            return retry_controller.execute(timeout_wrapper)
        return wrapper
    return decorator
