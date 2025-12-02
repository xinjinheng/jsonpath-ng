class JSONPathError(Exception):
    """Base exception class for all JSONPath errors."""
    pass


class JsonPathLexerError(JSONPathError):
    """Exception raised for lexer errors."""
    pass


class JsonPathParserError(JSONPathError):
    """Exception raised for parser errors."""
    pass


class JsonPathRuntimeError(JSONPathError):
    """Base exception class for all JSONPath runtime errors."""
    
    def __init__(self, message, jsonpath=None, data_snippet=None, position=None):
        super().__init__(message)
        self.jsonpath = jsonpath
        self.data_snippet = data_snippet
        self.position = position
        self.smart_hint = None
    
    def __str__(self):
        parts = [super().__str__()]
        if self.position:
            parts.append(f"Error at position: {self.position}")
        if self.jsonpath:
            parts.append(f"JSONPath: {self.jsonpath}")
        if self.data_snippet:
            parts.append(f"Data context: {self.data_snippet}")
        if self.smart_hint:
            parts.append(f"Hint: {self.smart_hint}")
        return "\n".join(parts)


class NullPointerException(JsonPathRuntimeError):
    """Exception raised when trying to access a property or method of None."""
    
    def __init__(self, message, jsonpath=None, data_snippet=None, position=None):
        super().__init__(message, jsonpath, data_snippet, position)
        self.smart_hint = "尝试访问 null 的子节点,可能需要添加空值判断 (?.)"


class TypeMismatchError(JsonPathRuntimeError):
    """Exception raised when an operation or function receives an argument of an inappropriate type."""
    
    def __init__(self, expected_type, actual_type, jsonpath=None, data_snippet=None, position=None):
        message = f"Expected type {expected_type}, got {actual_type}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.expected_type = expected_type
        self.actual_type = actual_type
        self.smart_hint = "检查操作数的类型是否与 JSONPath 表达式兼容"


class IndexOutOfBoundsError(JsonPathRuntimeError):
    """Exception raised when a sequence subscript is out of range."""
    
    def __init__(self, index, size, jsonpath=None, data_snippet=None, position=None):
        message = f"Index {index} out of range (size: {size})"
        super().__init__(message, jsonpath, data_snippet, position)
        self.index = index
        self.size = size
        self.smart_hint = "检查数组索引是否在有效范围内"


class KeyNotFoundError(JsonPathRuntimeError):
    """Exception raised when a dictionary key is not found."""
    
    def __init__(self, key, jsonpath=None, data_snippet=None, position=None):
        message = f"Key '{key}' not found"
        super().__init__(message, jsonpath, data_snippet, position)
        self.key = key
        self.smart_hint = "检查 JSON 数据中是否存在该字段"


class InvalidOperationError(JsonPathRuntimeError):
    """Exception raised when an invalid operation is performed."""
    
    def __init__(self, operation, jsonpath=None, data_snippet=None, position=None):
        message = f"Invalid operation: {operation}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.operation = operation
        self.smart_hint = "确保操作适用于当前数据类型"


class RecursionDepthExceededError(JsonPathRuntimeError):
    """Exception raised when recursion depth exceeds the maximum limit."""
    
    def __init__(self, max_depth, current_depth, jsonpath=None, data_snippet=None, position=None):
        message = f"Recursion depth exceeded: {current_depth} > {max_depth}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.max_depth = max_depth
        self.current_depth = current_depth
        self.smart_hint = "JSON 数据可能包含循环引用,考虑增加递归深度限制"


class MemoryLimitExceededError(JsonPathRuntimeError):
    """Exception raised when memory usage exceeds the maximum limit."""
    
    def __init__(self, limit, usage, jsonpath=None, data_snippet=None, position=None):
        message = f"Memory limit exceeded: {usage}MB > {limit}MB"
        super().__init__(message, jsonpath, data_snippet, position)
        self.limit = limit
        self.usage = usage
        self.smart_hint = "JSON 数据可能过大,考虑增加内存限制或优化查询"


class NetworkTimeoutError(JsonPathRuntimeError):
    """Exception raised when a network operation times out."""
    
    def __init__(self, timeout, retry_count=0, jsonpath=None, data_snippet=None, position=None):
        message = f"Network timeout after {timeout} seconds"
        if retry_count > 0:
            message += f" (retried {retry_count} times)"
        super().__init__(message, jsonpath, data_snippet, position)
        self.timeout = timeout
        self.retry_count = retry_count
        self.smart_hint = "检查网络连接或增加超时时间"


class FilterExpressionError(JsonPathRuntimeError):
    """Exception raised when a filter expression is invalid."""
    
    def __init__(self, expression, reason, jsonpath=None, data_snippet=None, position=None):
        message = f"Invalid filter expression '{expression}': {reason}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.expression = expression
        self.reason = reason
        self.smart_hint = "检查过滤器表达式的语法和逻辑是否正确"


class UpdateError(JsonPathRuntimeError):
    """Exception raised when an update operation fails."""
    
    def __init__(self, path, reason, jsonpath=None, data_snippet=None, position=None):
        message = f"Failed to update path '{path}': {reason}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.path = path
        self.reason = reason
        self.smart_hint = "确保路径存在且具有可写权限"


class InvalidArgumentError(JsonPathRuntimeError):
    """Exception raised when an invalid argument is passed to a function or method."""
    
    def __init__(self, param_name, expected, actual, jsonpath=None, data_snippet=None, position=None):
        message = f"Invalid argument for '{param_name}': expected {expected}, got {actual}"
        super().__init__(message, jsonpath, data_snippet, position)
        self.param_name = param_name
        self.expected = expected
        self.actual = actual
        self.smart_hint = "检查函数参数的类型和值是否正确"
