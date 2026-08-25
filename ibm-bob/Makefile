.PHONY: help setup dev-up dev-down dev-logs api-shell migrate test lint typecheck clean

# =============================================================================
# IBM BOB — Makefile
# =============================================================================

DOCKER_COMPOSE = docker compose
API_DIR        = apps/api
WEB_DIR        = apps/web

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
	  awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ---------------------------------------------------------------------------
# Environment
# ---------------------------------------------------------------------------

setup: ## Initial project setup (copy .env, install deps)
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env from .env.example"; fi
	@echo "Installing API dependencies..."
	cd $(API_DIR) && pip install -e ".[dev]"
	@echo "Installing Web dependencies..."
	cd $(WEB_DIR) && npm install

# ---------------------------------------------------------------------------
# Docker Services
# ---------------------------------------------------------------------------

dev-up: ## Start all Docker services
	$(DOCKER_COMPOSE) up -d

dev-up-build: ## Build and start all Docker services
	$(DOCKER_COMPOSE) up -d --build

dev-down: ## Stop all Docker services
	$(DOCKER_COMPOSE) down

dev-down-volumes: ## Stop all services and remove volumes (DATA LOSS)
	$(DOCKER_COMPOSE) down -v

dev-logs: ## Tail logs from all services
	$(DOCKER_COMPOSE) logs -f

dev-logs-api: ## Tail API logs
	$(DOCKER_COMPOSE) logs -f api

dev-logs-web: ## Tail Web logs
	$(DOCKER_COMPOSE) logs -f web

dev-ps: ## Show status of all services
	$(DOCKER_COMPOSE) ps

# ---------------------------------------------------------------------------
# API Development
# ---------------------------------------------------------------------------

api-dev: ## Run API in development mode (hot reload)
	cd $(API_DIR) && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

api-shell: ## Open shell in API container
	$(DOCKER_COMPOSE) exec api /bin/bash

# ---------------------------------------------------------------------------
# Database Migrations
# ---------------------------------------------------------------------------

migrate: ## Run Alembic migrations
	cd $(API_DIR) && alembic upgrade head

migrate-create: ## Create a new migration (use: make migrate-create MSG="description")
	cd $(API_DIR) && alembic revision --autogenerate -m "$(MSG)"

migrate-downgrade: ## Downgrade one migration
	cd $(API_DIR) && alembic downgrade -1

migrate-history: ## Show migration history
	cd $(API_DIR) && alembic history

# ---------------------------------------------------------------------------
# Testing
# ---------------------------------------------------------------------------

test: ## Run all tests
	cd $(API_DIR) && pytest tests/ -v --tb=short

test-unit: ## Run unit tests only
	cd $(API_DIR) && pytest tests/unit/ -v --tb=short

test-integration: ## Run integration tests only
	cd $(API_DIR) && pytest tests/integration/ -v --tb=short

test-cov: ## Run tests with coverage
	cd $(API_DIR) && pytest tests/ -v --tb=short --cov=app --cov-report=term-missing --cov-report=html

# ---------------------------------------------------------------------------
# Code Quality
# ---------------------------------------------------------------------------

lint: ## Run linting
	cd $(API_DIR) && ruff check app/ tests/

lint-fix: ## Fix auto-fixable lint issues
	cd $(API_DIR) && ruff check --fix app/ tests/

typecheck: ## Run type checking
	cd $(API_DIR) && mypy app/ --ignore-missing-imports

format: ## Format code
	cd $(API_DIR) && ruff format app/ tests/

# ---------------------------------------------------------------------------
# Web Development
# ---------------------------------------------------------------------------

web-dev: ## Run Next.js dev server
	cd $(WEB_DIR) && npm run dev

web-build: ## Build Next.js for production
	cd $(WEB_DIR) && npm run build

web-lint: ## Lint frontend code
	cd $(WEB_DIR) && npm run lint

# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

clean: ## Clean build artifacts and caches
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "htmlcov" -exec rm -rf {} + 2>/dev/null || true

status: ## Show service health
	@echo "=== Docker Services ==="
	$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "=== API Health ==="
	@curl -s http://localhost:8000/health || echo "API not reachable"
	@echo ""
	@echo "=== API Readiness ==="
	@curl -s http://localhost:8000/ready || echo "API not ready"
