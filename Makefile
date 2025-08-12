# Voice Extractor Makefile
# Provides common development tasks and shortcuts

.PHONY: help install test lint format clean docker-build docker-run docs

# Default target
help:
	@echo "Voice Extractor - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  install     Install dependencies"
	@echo "  test        Run tests with coverage"
	@echo "  test-fast   Run tests without coverage (faster)"
	@echo "  lint        Run linting checks"
	@echo "  format      Format code with black"
	@echo "  clean       Clean up temporary files"
	@echo ""
	@echo "Docker:"
	@echo "  docker-build    Build Docker image"
	@echo "  docker-run      Run Docker container"
	@echo "  docker-clean    Clean up Docker resources"
	@echo ""
	@echo "Documentation:"
	@echo "  docs        Build documentation"
	@echo "  docs-serve  Serve documentation locally"
	@echo ""
	@echo "Package:"
	@echo "  build       Build package"
	@echo "  install-dev Install package in development mode"
	@echo "  dist        Create distribution files"

# Development tasks
install:
	pip install -r requirements.txt
	pip install -e .

test:
	pytest tests/ --cov=. --cov-report=html --cov-report=xml

test-fast:
	pytest tests/ -v

lint:
	flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics
	flake8 . --count --exit-zero --max-complexity=10 --max-line-length=88 --statistics
	mypy . --ignore-missing-imports

format:
	black .
	isort .

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".coverage" -delete
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type d -name "chunks" -exec rm -rf {} +
	find . -type d -name "spleeter_chunks" -exec rm -rf {} +
	find . -type f -name "*.wav" -delete
	find . -type f -name "*.mp3" -delete
	find . -type f -name "*.mp4" -delete
	find . -type f -name "done.txt" -delete

# Docker tasks
docker-build:
	docker build -t voice-extractor .

docker-run:
	docker run -it --rm \
		-v $(PWD)/input:/app/input:ro \
		-v $(PWD)/output:/app/output \
		voice-extractor

docker-clean:
	docker system prune -f
	docker image prune -f

# Documentation tasks
docs:
	cd docs && make html

docs-serve:
	cd docs/_build/html && python -m http.server 8000

# Package tasks
build:
	python setup.py build

install-dev:
	pip install -e .

dist:
	python setup.py sdist bdist_wheel

# Quality checks
check: lint test
	@echo "All quality checks passed!"

# Pre-commit hook
pre-commit: format lint test
	@echo "Pre-commit checks completed successfully!"

# CI/CD tasks
ci: install test lint
	@echo "CI pipeline completed successfully!"

# Development environment setup
dev-setup: install
	pre-commit install
	@echo "Development environment setup complete!"

# Run the tool with example
run-example:
	python voiceextract.py --help

# Performance testing
benchmark:
	python -m pytest tests/ -m "slow" --benchmark-only

# Security checks
security:
	bandit -r .
	safety check

# Full development cycle
dev-cycle: clean install format lint test
	@echo "Development cycle completed successfully!"
