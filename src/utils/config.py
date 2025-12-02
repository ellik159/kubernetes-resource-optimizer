"""
Configuration loader
TODO: add validation for config values
"""
import yaml
import os
from pathlib import Path
from typing import Dict, Any

# hack: global config cache
_config_cache = None


def load_config(config_path: str = None) -> Dict[str, Any]:
    """
    Load configuration from YAML file
    
    Args:
        config_path: Path to config file (defaults to config/config.yaml)
    
    Returns:
        Configuration dict
    """
    global _config_cache
    if _config_cache is not None:
        return _config_cache  # simple cache, not thread safe but works
    
    if config_path is None:
        # Try to find config file
        possible_paths = [
            Path('config/config.yaml'),
            Path('config/config.example.yaml'),
            Path('../config/config.yaml'),
            Path('../config/config.example.yaml'),
        ]
        
        for path in possible_paths:
            if path.exists():
                config_path = str(path)
                break
    
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        _config_cache = config or {}
        return _config_cache
    
    # Return default config if no file found
    default_config = {
        'kubernetes': {},
        'analyzer': {
            'metrics_window': '7d',
            'percentile': 95
        },
        'optimizer': {
            'safety_margin': 0.2,
            'target_utilization': 0.8
        },
        'api': {
            'host': '0.0.0.0',
            'port': 8000
        }
    }
    _config_cache = default_config
    return default_config

# TODO: add function to reload config
# def reload_config():
#     global _config_cache
#     _config_cache = None
