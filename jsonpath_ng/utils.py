import time
import functools
import threading
import logging
from typing import Optional, Callable, Any
from jsonpath_ng.exceptions import NetworkTimeoutError, InvalidArgumentError

logger = logging.getLogger(__name__)


def timeout(seconds: float, retry_count: int = 0, retry_interval: float = 1.0):
    """
    A decorator that adds timeout control and retry mechanism to functions.
    
    Args:
        seconds: Maximum time allowed for function execution (in seconds)
        retry_count: Number of retries on timeout or other exceptions
        retry_interval: Time to wait between retries (in seconds)
    
    Returns:
        Decorated function with timeout and retry functionality
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if not isinstance(seconds, (int, float)) or seconds <= 0:
                raise InvalidArgumentError(
                    param_name="seconds",
                    expected="positive number",
                    actual=seconds
                )
            if not isinstance(retry_count, int) or retry_count < 0:
                raise InvalidArgumentError(
                    param_name="retry_count",
                    expected="non-negative integer",
                    actual=retry_count
                )
            if not isinstance(retry_interval, (int, float)) or retry_interval < 0:
                raise InvalidArgumentError(
                    param_name="retry_interval",
                    expected="non-negative number",
                    actual=retry_interval
                )
            
            last_exception = None
            attempt = 0
            
            while attempt <= retry_count:
                attempt += 1
                try:
                    return _run_with_timeout(func, seconds, args, kwargs)
                except NetworkTimeoutError as e:
                    last_exception = e
                    logger.warning(f"Attempt {attempt} timed out after {seconds} seconds")
                except Exception as e:
                    last_exception = e
                    logger.warning(f"Attempt {attempt} failed with error: {e}")
                
                if attempt <= retry_count:
                    logger.info(f"Retrying in {retry_interval} seconds...")
                    time.sleep(retry_interval)
            
            # All attempts failed
            logger.error(f"All {retry_count + 1} attempts failed")
            if isinstance(last_exception, NetworkTimeoutError):
                last_exception.retry_count = retry_count
            raise last_exception
        
        return wrapper
    return decorator


class TimeoutError(Exception):
    """Internal timeout exception for the timeout decorator."""
    pass


def _run_with_timeout(func: Callable, timeout_sec: float, args: tuple, kwargs: dict) -> Any:
    """Run a function with timeout using threading."""
    result = None
    exception = None
    
    def target():
        nonlocal result, exception
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            exception = e
    
    thread = threading.Thread(target=target)
    thread.daemon = True
    thread.start()
    thread.join(timeout_sec)
    
    if thread.is_alive():
        raise NetworkTimeoutError(timeout_sec)
    
    if exception is not None:
        raise exception
    
    return result


def desensitize_data(data: Any, sensitive_fields: Optional[list] = None) -> Any:
    """
    Desensitize sensitive data in JSON structures.
    
    Args:
        data: The data to desensitize
        sensitive_fields: List of sensitive field names to redact
        
    Returns:
        Desensitized data
    """
    if sensitive_fields is None:
        sensitive_fields = ['password', 'token', 'secret', 'api_key', 'key', 'auth']
    
    if isinstance(data, dict):
        result = {}
        for key, value in data.items():
            if any(sensitive in key.lower() for sensitive in sensitive_fields):
                result[key] = '***REDACTED***'
            else:
                result[key] = desensitize_data(value, sensitive_fields)
        return result
    elif isinstance(data, list):
        return [desensitize_data(item, sensitive_fields) for item in data]
    else:
        return data


def get_data_snippet(data: Any, max_length: int = 100) -> str:
    """
    Get a snippet of data for error messages.
    
    Args:
        data: The data to get snippet from
        max_length: Maximum length of the snippet
        
    Returns:
        String representation of data snippet
    """
    import json
    try:
        serialized = json.dumps(data, ensure_ascii=False)
        if len(serialized) > max_length:
            return serialized[:max_length] + '...'
        return serialized
    except Exception:
        return str(data)[:max_length] + '...' if len(str(data)) > max_length else str(data)


def validate_input_type(data: Any, expected_type: type) -> None:
    """
    Validate input data type.
    
    Args:
        data: Input data to validate
        expected_type: Expected data type
        
    Raises:
        InvalidArgumentError if type doesn't match
    """
    if not isinstance(data, expected_type):
        raise InvalidArgumentError(
            param_name="data",
            expected=expected_type.__name__,
            actual=type(data).__name__
        )


def measure_memory_usage() -> float:
    """
    Measure current memory usage in MB.
    
    Returns:
        Memory usage in MB
    """
    try:
        import psutil
        process = psutil.Process()
        return process.memory_info().rss / 1024 / 1024
    except ImportError:
        logger.warning("psutil not installed, cannot measure memory usage")
        return 0.0


class RecursionDepthLimiter:
    """A context manager for limiting recursion depth."""
    
    def __init__(self, max_depth: int):
        self.max_depth = max_depth
        self.original_limit = None
    
    def __enter__(self):
        self.original_limit = getattr(threading, 'get_recursion_limit', None)
        if self.original_limit is not None:
            import sys
            self.original_limit = sys.getrecursionlimit()
            sys.setrecursionlimit(self.max_depth)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.original_limit is not None:
            import sys
            sys.setrecursionlimit(self.original_limit)


class MemoryUsageMonitor:
    """A context manager for monitoring memory usage."""
    
    def __init__(self, max_memory: float):
        """
        Args:
            max_memory: Maximum allowed memory usage in MB
        """
        self.max_memory = max_memory
        self.start_memory = 0.0
    
    def __enter__(self):
        self.start_memory = measure_memory_usage()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:  # Only check on successful execution
            current_memory = measure_memory_usage()
            if current_memory > self.max_memory:
                from jsonpath_ng.exceptions import MemoryLimitExceededError
                raise MemoryLimitExceededError(self.max_memory, current_memory)
        return False
