# Kubernetes Resource Optimizer 🚀

A Python tool that analyzes your K8s cluster resource usage and recommends optimal resource requests/limits. Started this because I was tired of manually tweaking pod resources and dealing with OOMKilled errors all the time.

## What it does

Connects to your Kubernetes cluster, pulls metrics from pods, analyzes CPU/memory usage patterns, and suggests optimal resource configurations. Also does bin packing optimization to reduce cluster costs. Includes some basic FinOps automation features.

## Quick Start ⚡

```bash
# Clone and setup
git clone https://github.com/ellik159/k8s-resource-optimizer.git
cd k8s-resource-optimizer

python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Basic usage
python -m src.cli.main analyze --namespace default

# Or use the API
python -m src.api.server
```

## Features

- Real-time pod resource analysis from K8s metrics API
- ML-based recommendations for requests/limits (pretty basic ML tho)
- FinOps cost optimization 💰
- Bin packing algorithms for node optimization
- REST API with FastAPI
- CLI tool for quick analysis
- Prometheus metrics integration
- Report generation (JSON/HTML)
- YAML configuration support

## Architecture

```
src/
├── analyzer/     # Resource usage analysis
├── optimizer/    # Optimization algorithms  
├── api/          # FastAPI REST endpoints
├── cli/          # Command-line interface
└── utils/        # Helper functions
```

The analyzer pulls metrics from K8s API, the optimizer runs ML models and bin packing algorithms, results exposed via CLI or REST API. Nothing too fancy.

## Configuration

Copy `config/config.example.yaml` to `config/config.yaml` and adjust:

```yaml
kubernetes:
  context: "minikube"  # or your cluster context
  
analyzer:
  metrics_window: 7d
  sample_interval: 5m
  
optimizer:
  safety_margin: 0.2  # 20% buffer for recommendations
```

## API Usage

Start the server:
```bash
uvicorn src.api.server:app --reload
```

Endpoints:
- `GET /api/v1/analyze/{namespace}` - Analyze namespace
- `GET /api/v1/recommendations/{namespace}` - Get recommendations
- `POST /api/v1/optimize` - Run optimization
- `GET /api/v1/metrics` - Prometheus metrics

## CLI Usage

```bash
# Analyze specific namespace
python -m src.cli.main analyze -n production

# Generate report
python -m src.cli.main report -n production -o report.html

# Run optimizer
python -m src.cli.main optimize -n production --apply
```

## Docker

```bash
docker build -t k8s-optimizer .
docker run -v ~/.kube:/root/.kube k8s-optimizer analyze -n default
```

## TODO

- [ ] Add support for HPA analysis
- [ ] Implement cost estimation for different cloud providers (AWS/GCP/Azure)
- [ ] Better visualization dashboard (maybe Grafana?)
- [ ] Support for custom metrics beyond CPU/memory
- [ ] Integration tests with kind/minikube
- [ ] Add support for StatefulSets resource optimization
- [ ] Improve ML model accuracy (current model is pretty basic)
- [ ] Add webhook for automated recommendations

## Testing

```bash
pytest tests/ -v
```

Coverage is around 60% - mostly focused on core analyzer and optimizer logic. API tests are pretty basic, could use more work.

## Notes

The bin packing implementation uses a First Fit Decreasing algorithm which works well enough for most cases. Tried implementing Best Fit but it was slower and didn't give much better results tbh.

ML model is a simple RandomForest trained on historical usage patterns. Could probably improve accuracy with LSTM or something but this is good enough for now.

Prometheus integration works but you need to have prometheus-operator installed in your cluster. Sometimes the metrics API can be flaky.

Had some issues with memory parsing (Ki vs K units) that took a while to debug. Also CPU parsing for nanocores was annoying.

## License

MIT - do whatever you want with it

## Contributing

This is mainly a personal project but feel free to open issues or PRs. Response time might vary depending on how busy I am with work and other stuff.
