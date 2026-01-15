"""
Tests for optimizer module
"""
from src.optimizer import ResourceOptimizer

def test_optimizer_initialization():
    optimizer = ResourceOptimizer(safety_margin=0.2)
    assert optimizer.safety_margin == 0.2

def test_generate_recommendations():
    optimizer = ResourceOptimizer()
    analysis = {
        'pods': [{
            'name': 'test-pod',
            'containers': [{
                'name': 'app',
                'cpu_usage': {'avg': 100, 'p95': 150},
                'memory_usage': {'avg': 256, 'p95': 512}
            }]
        }]
    }
    recommendations = optimizer.generate_recommendations(analysis)
    assert 'pods' in recommendations
