import time
import logging
from typing import Dict, Any, Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)

# 性能统计存储
performance_stats: Dict[str, list] = {}

def set_debug_mode(enabled: bool) -> None:
    """设置调试模式"""
    from jsonpath_ng.jsonpath import debug_mode
    debug_mode = enabled
    logging.basicConfig(level=logging.DEBUG if enabled else logging.INFO)


def set_max_recursion_depth(depth: int) -> None:
    """设置最大递归深度"""
    from jsonpath_ng.jsonpath import max_recursion_depth
    max_recursion_depth = depth


def set_max_memory_usage(memory_mb: int) -> None:
    """设置最大内存使用限制（MB）"""
    from jsonpath_ng.jsonpath import max_memory_usage
    max_memory_usage = memory_mb * 1024 * 1024


@contextmanager
def measure_performance(operation_name: str):
    """性能统计上下文管理器"""
    start_time = time.time()
    start_memory = _get_memory_usage()
    
    yield
    
    end_time = time.time()
    end_memory = _get_memory_usage()
    
    elapsed_time = end_time - start_time
    memory_used = end_memory - start_memory
    
    if operation_name not in performance_stats:
        performance_stats[operation_name] = []
    
    performance_stats[operation_name].append({
        'elapsed_time': elapsed_time,
        'memory_used': memory_used
    })
    
    logger.debug(f"性能统计 - {operation_name}: 耗时 {elapsed_time:.4f}s, 内存增加 {memory_used/1024:.2f}KB")


def get_performance_summary() -> Dict[str, Any]:
    """获取性能统计摘要"""
    summary = {}
    
    for operation, stats in performance_stats.items():
        if not stats:
            continue
            
        avg_time = sum(s['elapsed_time'] for s in stats) / len(stats)
        avg_memory = sum(s['memory_used'] for s in stats) / len(stats)
        
        summary[operation] = {
            'count': len(stats),
            'average_time': avg_time,
            'average_memory': avg_memory,
            'total_time': sum(s['elapsed_time'] for s in stats),
            'total_memory': sum(s['memory_used'] for s in stats)
        }
    
    return summary


def reset_performance_stats() -> None:
    """重置性能统计数据"""
    global performance_stats
    performance_stats = {}


def _get_memory_usage() -> int:
    """获取当前进程内存使用（字节）"""
    try:
        import psutil
        process = psutil.Process()
        return process.memory_info().rss
    except ImportError:
        return 0

def visualize_path_matching(steps: list) -> str:
    """可视化路径匹配过程"""
    output = ["路径匹配可视化:"]
    for i, step in enumerate(steps):
        output.append(f"[{i+1}] {step}")
    return "\n".join(output)