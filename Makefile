.PHONY: help test run docker-build

help:
	@echo "Available commands:"
	@echo "  make test      - Run tests"
	@echo "  make run       - Run the CLI"
	@echo "  make docker-build - Build Docker image"

test:
	pytest tests/ -v

run:
	python -m src.cli.main --help

docker-build:
	docker build -t k8s-optimizer .
