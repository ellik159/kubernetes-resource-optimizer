"""
Test configuration
"""
import pytest


@pytest.fixture
def sample_pod_data():
    """Sample pod data for testing"""
    return {
        'namespace': 'default',
        'pods': [
            {
                'name': 'test-pod-1',
                'status': 'Running',
                'node': 'node-1',
                'containers': [
                    {
                        'name': 'container-1',
                        'image': 'nginx:latest',
                        'requests': {
                            'cpu': 100,
                            'memory': 128 * 1024 * 1024
                        },
                        'limits': {
                            'cpu': 200,
                            'memory': 256 * 1024 * 1024
                        },
                        'current_usage': {
                            'cpu': 50,
                            'memory': 64 * 1024 * 1024
                        }
                    }
                ]
            }
        ]
    }


@pytest.fixture
def sample_nodes():
    """Sample node data for testing"""
    return {
        'node-1': {
            'capacity': {
                'cpu': 4000,
                'memory': 8 * 1024 * 1024 * 1024
            },
            'allocatable': {
                'cpu': 3800,
                'memory': 7.5 * 1024 * 1024 * 1024
            }
        },
        'node-2': {
            'capacity': {
                'cpu': 4000,
                'memory': 8 * 1024 * 1024 * 1024
            },
            'allocatable': {
                'cpu': 3800,
                'memory': 7.5 * 1024 * 1024 * 1024
            }
        }
    }
