# OpenRates Development Makefile

.PHONY: help install dev-install test lint format type-check clean build docs serve migrate seed shell docker-build docker-run

# Default target
help: ## Show this help message
	@echo "OpenRates Development Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Installation
install: ## Install production dependencies
	uv sync --no-dev

dev-install: ## Install development dependencies
	uv sync

# Testing
test: ## Run all tests
	uv run pytest

test-cov: ## Run tests with coverage
	uv run pytest --cov=opengovrates --cov-report=html --cov-report=term

test-unit: ## Run unit tests only
	uv run pytest tests/unit/

test-integration: ## Run integration tests only
	uv run pytest tests/integration/

test-e2e: ## Run end-to-end tests only
	uv run pytest tests/e2e/

# Code Quality
lint: ## Run all linters
	uv run ruff check .
	uv run mypy src/
	uv run bandit -r src/

format: ## Format code with black and isort
	uv run black src/ tests/
	uv run isort src/ tests/

type-check: ## Run mypy type checking
	uv run mypy src/

security-scan: ## Run security scanning
	uv run bandit -r src/
	uv run safety check

# Development
clean: ## Clean up cache files and build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +
	find . -type d -name .pytest_cache -exec rm -rf {} +
	find . -type d -name htmlcov -exec rm -rf {} +
	rm -rf build/ dist/ .coverage

# Building
build: ## Build the package
	uv build

# Database
migrate: ## Run database migrations
	uv run alembic upgrade head

migrate-create: ## Create a new migration
	uv run alembic revision --autogenerate -m "$(msg)"

seed: ## Seed database with initial data
	uv run python -m opengovrates.cli db seed

# Development Server
serve: ## Start development server
	uv run uvicorn opengovrates.web.app:app --reload --host 0.0.0.0 --port 8000

serve-prod: ## Start production server
	uv run uvicorn opengovrates.web.app:app --host 0.0.0.0 --port 8000 --workers 4

# Docker
docker-build: ## Build Docker image
	docker build -t opengovrates:latest .

docker-run: ## Run Docker container
	docker run -p 8000:8000 opengovrates:latest

docker-compose-up: ## Start services with docker-compose
	docker-compose up -d

docker-compose-down: ## Stop services with docker-compose
	docker-compose down

# Documentation
docs: ## Build documentation
	uv run mkdocs build

docs-serve: ## Serve documentation locally
	uv run mkdocs serve

# Shell
shell: ## Start Python shell with project context
	uv run python -c "import IPython; IPython.embed()"

# Pre-commit
pre-commit-install: ## Install pre-commit hooks
	pre-commit install

pre-commit-run: ## Run pre-commit on all files
	pre-commit run --all-files

# CI/CD
ci: ## Run full CI pipeline locally
	make lint
	make type-check
	make test-cov
	make security-scan

# Deployment helpers
deploy-staging: ## Deploy to staging environment
	@echo "Deploying to staging..."
	# Add your staging deployment commands here

deploy-prod: ## Deploy to production environment
	@echo "Deploying to production..."
	# Add your production deployment commands here

# Performance testing
perf-test: ## Run performance tests
	uv run locust -f tests/performance/locustfile.py

# Database shell
db-shell: ## Open database shell
	uv run python -c "from opengovrates.core.database import get_db; db = get_db(); # Add your database shell code here"

# Logs
logs: ## Show application logs
	tail -f logs/app.log

# Environment
env-check: ## Check environment setup
	@echo "Python version: $$(python --version)"
	@echo "UV version: $$(uv --version)"
	@echo "Environment: $$(echo $$OPENRATES_ENV || echo 'development')"

# Health checks
health: ## Run health checks
	curl -f http://localhost:8000/health || echo "Service not healthy"