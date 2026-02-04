.PHONY: help install test lint format clean docker-build docker-up docker-down docker-logs setup build-indexes query benchmark interactive

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)RAG Binary Quantization - Makefile Commands$(NC)"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "Usage:\n  make $(GREEN)<target>$(NC)\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(YELLOW)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Development

install: ## Install dependencies with Poetry
	@echo "$(BLUE)Installing dependencies...$(NC)"
	poetry install
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

test: ## Run tests with pytest
	@echo "$(BLUE)Running tests...$(NC)"
	poetry run pytest -v
	@echo "$(GREEN)✓ Tests completed$(NC)"

test-cov: ## Run tests with coverage
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	poetry run pytest --cov=src/rag_bq --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Coverage report generated$(NC)"

lint: ## Run linters (ruff, mypy)
	@echo "$(BLUE)Running linters...$(NC)"
	poetry run ruff check src/
	poetry run mypy src/
	@echo "$(GREEN)✓ Linting completed$(NC)"

format: ## Format code with black
	@echo "$(BLUE)Formatting code...$(NC)"
	poetry run black src/ tests/ scripts/
	@echo "$(GREEN)✓ Code formatted$(NC)"

clean: ## Clean up cache and temporary files
	@echo "$(BLUE)Cleaning up...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/ .coverage dist/ build/
	@echo "$(GREEN)✓ Cleaned up$(NC)"

##@ Application

setup: ## Setup data (download SQuAD)
	@echo "$(BLUE)Setting up data...$(NC)"
	poetry run setup-data
	@echo "$(GREEN)✓ Data setup completed$(NC)"

build-indexes: ## Build both vector store indexes
	@echo "$(BLUE)Building indexes (this will take ~30-40 minutes)...$(NC)"
	poetry run build-all
	@echo "$(GREEN)✓ Indexes built$(NC)"

build-standard: ## Build standard index only
	@echo "$(BLUE)Building standard index...$(NC)"
	poetry run build-standard
	@echo "$(GREEN)✓ Standard index built$(NC)"

build-bq: ## Build binary quantized index only
	@echo "$(BLUE)Building binary quantized index...$(NC)"
	poetry run build-bq
	@echo "$(GREEN)✓ Binary quantized index built$(NC)"

query: ## Query with binary quantized retriever (usage: make query Q="your question")
	@if [ -z "$(Q)" ]; then \
		echo "$(RED)Error: Please provide a query with Q=\"your question\"$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Querying: $(Q)$(NC)"
	poetry run query-bq "$(Q)"

query-compare: ## Compare both retrievers (usage: make query-compare Q="your question")
	@if [ -z "$(Q)" ]; then \
		echo "$(RED)Error: Please provide a query with Q=\"your question\"$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Comparing retrievers for: $(Q)$(NC)"
	poetry run query-compare "$(Q)"

benchmark: ## Run performance benchmark
	@echo "$(BLUE)Running benchmark...$(NC)"
	poetry run benchmark
	@echo "$(GREEN)✓ Benchmark completed$(NC)"

interactive: ## Start interactive query mode
	@echo "$(BLUE)Starting interactive mode...$(NC)"
	poetry run rag-interactive

##@ Docker

docker-build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	docker-compose build
	@echo "$(GREEN)✓ Docker images built$(NC)"

docker-up: ## Start all services (Qdrant + Ollama)
	@echo "$(BLUE)Starting services...$(NC)"
	docker-compose up -d qdrant ollama
	@echo "$(GREEN)✓ Services started$(NC)"
	@echo "$(YELLOW)Qdrant: http://localhost:6333$(NC)"
	@echo "$(YELLOW)Ollama: http://localhost:11434$(NC)"

docker-up-dev: ## Start all services in development mode
	@echo "$(BLUE)Starting services in dev mode...$(NC)"
	docker-compose --profile dev up -d
	@echo "$(GREEN)✓ Services started$(NC)"

docker-up-prod: ## Start all services in production mode
	@echo "$(BLUE)Starting services in prod mode...$(NC)"
	docker-compose --profile prod up -d
	@echo "$(GREEN)✓ Services started$(NC)"

docker-down: ## Stop all services
	@echo "$(BLUE)Stopping services...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

docker-down-v: ## Stop all services and remove volumes
	@echo "$(BLUE)Stopping services and removing volumes...$(NC)"
	docker-compose down -v
	@echo "$(GREEN)✓ Services stopped and volumes removed$(NC)"

docker-logs: ## View logs from all services
	docker-compose logs -f

docker-logs-qdrant: ## View Qdrant logs
	docker-compose logs -f qdrant

docker-logs-ollama: ## View Ollama logs
	docker-compose logs -f ollama

docker-logs-app: ## View app logs
	docker-compose logs -f rag-app

docker-exec: ## Execute command in app container (usage: make docker-exec CMD="bash")
	@if [ -z "$(CMD)" ]; then \
		docker-compose exec rag-app bash; \
	else \
		docker-compose exec rag-app $(CMD); \
	fi

docker-build-indexes: ## Build indexes using Docker
	@echo "$(BLUE)Building indexes in Docker...$(NC)"
	docker-compose --profile builder up rag-builder
	@echo "$(GREEN)✓ Indexes built$(NC)"

docker-clean: ## Clean Docker resources
	@echo "$(BLUE)Cleaning Docker resources...$(NC)"
	docker-compose down -v --remove-orphans
	docker system prune -f
	@echo "$(GREEN)✓ Docker cleaned$(NC)"

##@ Quick Start

quickstart: install docker-up setup ## Complete setup (install, start services, download data)
	@echo "$(GREEN)✓ Quick start completed!$(NC)"
	@echo "$(YELLOW)Next steps:$(NC)"
	@echo "  1. Run: $(GREEN)make build-indexes$(NC) (takes ~30-40 min)"
	@echo "  2. Run: $(GREEN)make interactive$(NC) or $(GREEN)make query Q=\"your question\"$(NC)"

##@ Services

ollama-pull: ## Pull Ollama model
	@echo "$(BLUE)Pulling Ollama model...$(NC)"
	docker-compose exec ollama ollama pull llama3.2:1b
	@echo "$(GREEN)✓ Model pulled$(NC)"

ollama-list: ## List Ollama models
	docker-compose exec ollama ollama list

qdrant-health: ## Check Qdrant health
	@curl -f http://localhost:6333/health && echo "$(GREEN)✓ Qdrant is healthy$(NC)" || echo "$(RED)✗ Qdrant is not responding$(NC)"

services-status: ## Check status of all services
	@echo "$(BLUE)Checking services...$(NC)"
	@echo -n "Qdrant: "
	@curl -sf http://localhost:6333/health > /dev/null && echo "$(GREEN)✓ Running$(NC)" || echo "$(RED)✗ Not running$(NC)"
	@echo -n "Ollama: "
	@curl -sf http://localhost:11434 > /dev/null && echo "$(GREEN)✓ Running$(NC)" || echo "$(RED)✗ Not running$(NC)"
