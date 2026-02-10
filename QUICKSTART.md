# Quick Start Guide

## Installation
```bash
pip install -r requirements.txt
```

## Basic Usage
```python
from src.analyzer import ResourceAnalyzer

analyzer = ResourceAnalyzer()
results = analyzer.analyze_pod_resources('default')
print(results)
```

## Running Tests
```bash
pytest tests/
```

## Notes
- Needs Python 3.8+
- Configure .env file for database (not implemented yet)
- Kubeconfig should be in default location
