.PHONY: help install lint format type-check test test-unit test-integration docker-up docker-down docker-build docker-logs clean

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -e ".[dev]"
	pre-commit install

lint: ## Run ruff linter
	ruff check .

format: ## Run ruff formatter
	ruff format .

type-check: ## Run mypy type checker
	mypy .

test: ## Run all tests
	pytest

test-unit: ## Run unit tests
	pytest tests/unit

test-integration: ## Run integration tests
	pytest tests/integration

docker-up: ## Start docker stack
	docker compose up -d

docker-down: ## Stop docker stack
	docker compose down

docker-build: ## Build docker images
	docker compose build

docker-logs: ## Tail docker logs
	docker compose logs -f

clean: ## Clean generated files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
