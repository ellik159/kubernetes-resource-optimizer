"""
Configuration loader
"""
import yaml
import os
from pathlib import Path

def load_config():
    # TODO: implement proper config loading
    return {
        'kubernetes': {},
        'analyzer': {},
        'optimizer': {}
    }
