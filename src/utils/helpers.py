"""
Utility functions
"""
from typing import Dict, Any


def format_cpu(millicores: float) -> str:
    """Format CPU millicores to human-readable string"""
    if millicores >= 1000:
        return f"{millicores / 1000:.2f}"
    return f"{int(millicores)}m"


def format_memory(bytes_val: int) -> str:
    """Format memory bytes to human-readable string"""
    units = [
        (1024 ** 4, 'Ti'),
        (1024 ** 3, 'Gi'),
        (1024 ** 2, 'Mi'),
        (1024, 'Ki'),
    ]
    
    for divisor, unit in units:
        if bytes_val >= divisor:
            return f"{bytes_val / divisor:.2f}{unit}"
    
    return f"{bytes_val}B"


def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Calculate percentage change between two values"""
    if old_value == 0:
        return 0.0
    return ((new_value - old_value) / old_value) * 100
