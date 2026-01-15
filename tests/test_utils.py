"""
Tests for utility functions
"""
import pytest
from src.utils.helpers import format_cpu, format_memory, calculate_percentage_change


def test_format_cpu_millicores():
    """Test CPU formatting with millicores"""
    assert format_cpu(100) == '100m'
    assert format_cpu(500) == '500m'


def test_format_cpu_cores():
    """Test CPU formatting with cores"""
    assert format_cpu(1000) == '1.00'
    assert format_cpu(2500) == '2.50'


def test_format_memory():
    """Test memory formatting"""
    assert format_memory(1024) == '1.00Ki'
    assert format_memory(1024 * 1024) == '1.00Mi'
    assert format_memory(2 * 1024 * 1024 * 1024) == '2.00Gi'


def test_calculate_percentage_change():
    """Test percentage change calculation"""
    assert calculate_percentage_change(100, 150) == 50.0
    assert calculate_percentage_change(100, 50) == -50.0
    assert calculate_percentage_change(0, 100) == 0.0
