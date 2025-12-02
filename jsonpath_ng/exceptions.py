class JSONPathError(Exception):
    pass


class JsonPathLexerError(JSONPathError):
    pass


class JsonPathParserError(JSONPathError):
    pass


# 运行时异常基类
class JsonPathRuntimeError(JSONPathError):
    def __init__(self, message, path=None, json_data=None, context=None):
        self.path = path
        self.json_data = json_data
        self.context = context
        
        # 构建更详细的错误信息
        detailed_message = message
        if path:
            detailed_message += f"，路径: {path}"
        if context:
            detailed_message += f"，上下文: {context}"
        
        super().__init__(detailed_message)
    
    def __str__(self):
        return self.args[0]


# 细分异常类型
class NullPointerException(JsonPathRuntimeError):
    pass


class TypeMismatchError(JsonPathRuntimeError):
    pass


class IndexOutOfBoundsError(JsonPathRuntimeError):
    pass


class NetworkTimeoutError(JsonPathRuntimeError):
    pass


class InvalidParameterError(JsonPathRuntimeError):
    pass


class RecursionDepthExceededError(JsonPathRuntimeError):
    pass


class MemoryOverflowError(JsonPathRuntimeError):
    pass


class OperationFailedError(JsonPathRuntimeError):
    pass


# 异常安全导航相关
def safe_navigate(func):
    """异常安全导航装饰器，用于在访问属性或方法时捕获并处理异常"""
    from functools import wraps
    
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            return result
        except NullPointerException:
            return None
        except TypeMismatchError:
            return None
        except IndexOutOfBoundsError:
            return None
        except OperationFailedError:
            return None
        except AttributeError:
            return None
        except KeyError:
            return None
        except IndexError:
            return None
    
    return wrapper
    pass
