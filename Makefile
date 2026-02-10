.PHONY: help install install-dev lint format typecheck test test-unit test-integration test-coverage clean run

help:  ## Show this help message
	@echo "Usage: make [target]"
	@echo ""
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

install:  ## Install package
	pip install -e .

install-dev:  ## Install package with dev dependencies
	pip install -e ".[dev]"
	pre-commit install

lint:  ## Run linter
	ruff check src tests

format:  ## Format code
	ruff format src tests

typecheck:  ## Run type checker
	mypy src/atlas_cycle

test:  ## Run all tests
	pytest

test-unit:  ## Run unit tests only
	pytest tests/unit -v

test-integration:  ## Run integration tests only
	pytest tests/integration -v

test-coverage:  ## Run tests with coverage report
	pytest --cov=atlas_cycle --cov-report=html --cov-report=term

test-fast:  ## Run fast tests only (skip slow and LLM tests)
	pytest -m "not slow and not llm"

clean:  ## Clean build artifacts
	rm -rf build dist *.egg-info
	rm -rf htmlcov .coverage .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run:  ## Run example discovery task
	atlas-cycle run --objective "Optimize f(x)=x^2+2x+1" --domain math

check:  ## Run all checks (lint, typecheck, test)
	@echo "Running linter..."
	@make lint
	@echo "\nRunning type checker..."
	@make typecheck
	@echo "\nRunning tests..."
	@make test-fast
	@echo "\n✅ All checks passed!"
