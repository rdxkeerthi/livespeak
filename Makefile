# LiveSpeak Makefile

.PHONY: help install test lint format clean docker-build docker-run k8s-deploy demo benchmark

# Default target
.DEFAULT_GOAL := help

# Variables
PYTHON := python
PIP := pip
DOCKER := docker
KUBECTL := kubectl
PYTEST := pytest

help: ## Show this help message
	@echo "LiveSpeak - AI-Based Live Event Captioning"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	$(PIP) install -r requirements.txt
	@echo "✓ Dependencies installed"

install-dev: ## Install development dependencies
	$(PIP) install -r requirements.txt
	$(PIP) install pytest pytest-cov pytest-asyncio black flake8 mypy
	@echo "✓ Development dependencies installed"

test: ## Run tests
	$(PYTEST) tests/ -v

test-cov: ## Run tests with coverage
	$(PYTEST) tests/ --cov=src --cov-report=term-missing --cov-report=html
	@echo "✓ Coverage report: htmlcov/index.html"

lint: ## Run linting
	flake8 src/ --max-line-length=100
	@echo "✓ Linting passed"

format: ## Format code with black
	black src/ tests/
	@echo "✓ Code formatted"

type-check: ## Run type checking
	mypy src/
	@echo "✓ Type checking passed"

clean: ## Clean temporary files
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache .coverage htmlcov
	@echo "✓ Cleaned temporary files"

download-models: ## Download ASR models
	$(PYTHON) scripts/download_models.py
	@echo "✓ Models downloaded"

demo: ## Run demo
	$(PYTHON) scripts/demo.py

benchmark: ## Run benchmarks
	$(PYTHON) scripts/benchmark.py

run: ## Run backend service
	$(PYTHON) src/cloud/asr_service.py

run-web: ## Run web interface
	cd web && npm run dev

docker-build: ## Build Docker image
	$(DOCKER) build -t livespeak:latest .
	@echo "✓ Docker image built"

docker-build-gpu: ## Build Docker image with GPU support
	$(DOCKER) build -t livespeak:gpu --target gpu .
	@echo "✓ Docker GPU image built"

docker-run: ## Run Docker container
	$(DOCKER) run -d -p 8000:8000 -p 8001:8001 --name livespeak livespeak:latest
	@echo "✓ Docker container started"

docker-stop: ## Stop Docker container
	$(DOCKER) stop livespeak
	$(DOCKER) rm livespeak
	@echo "✓ Docker container stopped"

docker-compose-up: ## Start services with docker-compose
	docker-compose up -d
	@echo "✓ Services started"

docker-compose-down: ## Stop services with docker-compose
	docker-compose down
	@echo "✓ Services stopped"

k8s-deploy: ## Deploy to Kubernetes
	$(KUBECTL) apply -f k8s/namespace.yaml
	$(KUBECTL) apply -f k8s/pvc.yaml
	$(KUBECTL) apply -f k8s/configmap.yaml
	$(KUBECTL) apply -f k8s/deployment.yaml
	$(KUBECTL) apply -f k8s/service.yaml
	$(KUBECTL) apply -f k8s/hpa.yaml
	@echo "✓ Deployed to Kubernetes"

k8s-status: ## Check Kubernetes deployment status
	$(KUBECTL) get pods -n livespeak
	$(KUBECTL) get svc -n livespeak

k8s-logs: ## View Kubernetes logs
	$(KUBECTL) logs -f -n livespeak -l app=livespeak

k8s-delete: ## Delete Kubernetes deployment
	$(KUBECTL) delete -f k8s/
	@echo "✓ Kubernetes deployment deleted"

setup: ## Run setup script
	bash scripts/setup.sh

docs: ## Generate documentation
	@echo "Documentation available in docs/"
	@echo "  - README.md"
	@echo "  - QUICKSTART.md"
	@echo "  - docs/API.md"
	@echo "  - docs/ARCHITECTURE.md"
	@echo "  - docs/DEPLOYMENT.md"

all: install test lint ## Install, test, and lint

.PHONY: install install-dev test test-cov lint format type-check clean \
        download-models demo benchmark run run-web \
        docker-build docker-build-gpu docker-run docker-stop \
        docker-compose-up docker-compose-down \
        k8s-deploy k8s-status k8s-logs k8s-delete \
        setup docs all help
