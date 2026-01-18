"""
Configuration loader
"""
import yaml
import os
from pathlib import Path

def load_config(config_path=None):
    if config_path is None:
        possible_paths = [
            Path('config/config.yaml'),
            Path('config/config.example.yaml'),
        ]
        
        for path in possible_paths:
            if path.exists():
                config_path = str(path)
                break
    
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return yaml.safe_load(f) or {}
    
    return {
        'kubernetes': {},
        'analyzer': {'metrics_window': '7d'},
        'optimizer': {'safety_margin': 0.2}
    }
