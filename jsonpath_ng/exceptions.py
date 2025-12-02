import traceback
import re
from typing import Optional, Any, Dict


class JSONPathError(Exception):
    """Base class for all JSONPath errors"""
    pass


class JsonPathLexerError(JSONPathError):
    """Raised when there is a lexing error"""
    pass


class JsonPathParserError(JSONPathError):
    """Raised when there is a parsing error"""
    def __init__(self, message: str, expr: Optional[str] = None, position: Optional[int] = None):
        super().__init__(message)
        self.expr = expr
        self.position = position
        
    def __str__(self) -> str:
        if self.expr and self.position is not None:
            pointer = " " * self.position + "^"
            return f"{super().__str__()}\n\n{self.expr}\n{pointer}"
        return super().__str__()


class JsonPathRuntimeError(JSONPathError):
    """Base class for all JSONPath runtime errors"""
    def __init__(self, message: str, path: Optional[str] = None, data: Optional[Any] = None):
        super().__init__(message)
        self.path = path
        self.data = self._sanitize_data(data)
    
    def _sanitize_data(self, data: Any) -> Any:
        """Sanitize sensitive data in error messages"""
        if isinstance(data, dict):
            sanitized = {}
            for key, value in data.items():
                if any(sensitive in key.lower() for sensitive in ["password", "secret", "token", "key"]):
                    sanitized[key] = "***REDACTED***"
                else:
                    sanitized[key] = self._sanitize_data(value)
            return sanitized
        elif isinstance(data, list):
            return [self._sanitize_data(item) for item in data]
        return data


class NullPointerException(JsonPathRuntimeError):
    """Raised when trying to access a property of a null value"""
    def __init__(self, path: str, data: Any = None):
        message = f"尝试访问 null 值的属性或索引，请检查路径 '{path}'"
        super().__init__(message, path=path, data=data)


class TypeMismatchError(JsonPathRuntimeError):
    """Raised when the data type does not match what was expected"""
    def __init__(self, path: str, expected_type: str, actual_type: str, data: Any = None):
        message = f"类型不匹配：路径 '{path}' 需要 {expected_type} 类型，但实际是 {actual_type} 类型"
        super().__init__(message, path=path, data=data)


class IndexOutOfBoundsError(JsonPathRuntimeError):
    """Raised when trying to access an index that is out of bounds"""
    def __init__(self, path: str, index: int, length: int, data: Any = None):
        message = f"索引越界：路径 '{path}' 尝试访问索引 {index}，但数组长度为 {length}"
        super().__init__(message, path=path, data=data)


class KeyNotFoundError(JsonPathRuntimeError):
    """Raised when trying to access a key that does not exist in a dictionary"""
    def __init__(self, path: str, key: str, data: Any = None):
        message = f"键不存在：路径 '{path}' 中未找到键 '{key}'"
        super().__init__(message, path=path, data=data)


class PathNotFoundError(JsonPathRuntimeError):
    """Raised when the JSONPath does not match any elements"""
    def __init__(self, path: str, data: Any = None):
        message = f"路径未找到：表达式 '{path}' 在提供的数据中未找到任何匹配项"
        super().__init__(message, path=path, data=data)


class RecursionDepthExceededError(JsonPathRuntimeError):
    """Raised when the recursion depth exceeds the maximum allowed"""
    def __init__(self, path: str, max_depth: int, data: Any = None):
        message = f"递归深度超限：路径 '{path}' 超过最大递归深度 {max_depth}"
        super().__init__(message, path=path, data=data)


class MemoryLimitExceededError(JsonPathRuntimeError):
    """Raised when the memory usage exceeds the maximum allowed"""
    def __init__(self, path: str, memory_used: int, memory_limit: int, data: Any = None):
        message = f"内存超限：路径 '{path}' 使用内存 {memory_used/1024/1024:.2f}MB，超过限制 {memory_limit/1024/1024:.2f}MB"
        super().__init__(message, path=path, data=data)


class NetworkTimeoutError(JsonPathRuntimeError):
    """Raised when a network request times out"""
    def __init__(self, url: str, timeout: float, data: Any = None):
        message = f"网络超时：请求 {url} 在 {timeout} 秒内未响应"
        super().__init__(message, path=url, data=data)


class RetryExhaustedError(JsonPathRuntimeError):
    """Raised when all retry attempts have been exhausted"""
    def __init__(self, attempts: int, data: Any = None):
        message = f"重试耗尽：已尝试 {attempts} 次均失败"
        super().__init__(message, data=data)


class InvalidArgumentError(JsonPathRuntimeError):
    """Raised when an invalid argument is passed to a function"""
    def __init__(self, func_name: str, arg_name: str, arg_value: Any, reason: str = None):
        message = f"无效参数：函数 {func_name} 的参数 {arg_name} 值为 {repr(arg_value)}"
        if reason:
            message += f"，原因：{reason}"
        super().__init__(message)
