# Kubernetes Resource Optimizer 🚀

A Python tool that analyzes your K8s cluster resource usage and recommends optimal resource requests/limits. Started this because I was tired of manually tweaking pod resources.

## What it does

Connects to your Kubernetes cluster, pulls metrics from pods, analyzes CPU/memory usage patterns, and suggests optimal resource configurations.

## Quick Start

```bash
pip install -r requirements.txt
python -m src.cli.main analyze --namespace default
```

## Features

- Basic pod resource analysis
- Resource recommendations with safety margins
- CLI interface
- REST API (FastAPI)

## TODO

- Connect to actual K8s API
- Implement bin packing optimization
- Add Prometheus metrics
- Generate reports
- Add tests
