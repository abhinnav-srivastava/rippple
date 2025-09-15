# Makefile for Impact Analyzer
# Provides convenient commands for development and deployment

.PHONY: help setup install test clean lint format build

# Default target
help:
	@echo "Impact Analyzer - Available Commands:"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  setup          - Setup development environment"
	@echo "  install        - Install as Python package"
	@echo "  install-dev    - Install with development dependencies"
	@echo ""
	@echo "Development:"
	@echo "  test           - Run tests"
	@echo "  lint           - Run linting checks"
	@echo "  format         - Format code with black"
	@echo "  clean          - Clean build artifacts"
	@echo ""
	@echo "Analysis:"
	@echo "  analyze        - Run impact analysis on recent changes"
	@echo "  analyze-staged - Run impact analysis on staged changes"
	@echo "  quick-analyze  - Quick analysis with report opening"
	@echo ""
	@echo "Documentation:"
	@echo "  docs           - Generate documentation"
	@echo "  serve-docs     - Serve documentation locally"
	@echo ""

# Setup development environment
setup:
	@echo "🚗 Setting up Impact Analyzer development environment..."
	@if [ -f "scripts/setup.sh" ]; then \
		chmod +x scripts/setup.sh && ./scripts/setup.sh; \
	else \
		echo "❌ Setup script not found"; \
		exit 1; \
	fi

# Install as Python package
install:
	@echo "📦 Installing Impact Analyzer..."
	pip install -e .

# Install with development dependencies
install-dev:
	@echo "📦 Installing Impact Analyzer with development dependencies..."
	pip install -e ".[dev,security,performance]"

# Run tests
test:
	@echo "🧪 Running tests..."
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

# Run linting
lint:
	@echo "🔍 Running linting checks..."
	flake8 src/ cli/ tests/ --max-line-length=100 --ignore=E203,W503
	mypy src/ cli/ --ignore-missing-imports

# Format code
format:
	@echo "🎨 Formatting code..."
	black src/ cli/ tests/ --line-length=100

# Clean build artifacts
clean:
	@echo "🧹 Cleaning build artifacts..."
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	rm -rf reports/
	rm -rf logs/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Run impact analysis
analyze:
	@echo "🔍 Running impact analysis..."
	python cli/impact_analyzer.py analyze --format html --output-dir reports

# Analyze staged changes
analyze-staged:
	@echo "🔍 Running impact analysis on staged changes..."
	python cli/impact_analyzer.py analyze-staged --format html --output-dir reports

# Quick analysis
quick-analyze:
	@echo "⚡ Running quick impact analysis..."
	python cli/impact_analyzer.py analyze --format html --output-dir reports
	@if command -v xdg-open >/dev/null 2>&1; then \
		xdg-open reports/latest_report.html; \
	elif command -v open >/dev/null 2>&1; then \
		open reports/latest_report.html; \
	else \
		echo "Report generated: reports/latest_report.html"; \
	fi

# Generate documentation
docs:
	@echo "📚 Generating documentation..."
	@if command -v pandoc >/dev/null 2>&1; then \
		pandoc README.md -o docs/README.html; \
		pandoc docs/usage.md -o docs/usage.html; \
		pandoc docs/configuration.md -o docs/configuration.html; \
		pandoc docs/development.md -o docs/development.html; \
		echo "✅ Documentation generated in docs/"; \
	else \
		echo "⚠️  pandoc not found, skipping HTML generation"; \
	fi

# Serve documentation locally
serve-docs:
	@echo "🌐 Serving documentation locally..."
	@if command -v python3 >/dev/null 2>&1; then \
		cd docs && python3 -m http.server 8000; \
	elif command -v python >/dev/null 2>&1; then \
		cd docs && python -m http.server 8000; \
	else \
		echo "❌ Python not found"; \
		exit 1; \
	fi

# Build package
build: clean
	@echo "🏗️  Building package..."
	python setup.py sdist bdist_wheel

# Upload to PyPI (requires twine)
upload: build
	@echo "📤 Uploading to PyPI..."
	twine upload dist/*

# Security scan
security:
	@echo "🔒 Running security scans..."
	safety check
	bandit -r src/ cli/

# Performance test
performance:
	@echo "⚡ Running performance tests..."
	python -m memory_profiler cli/impact_analyzer.py analyze --format json --output-dir reports

# Full CI pipeline simulation
ci: clean install-dev lint test security
	@echo "✅ CI pipeline completed successfully"

# Docker build
docker-build:
	@echo "🐳 Building Docker image..."
	docker build -t impact-analyzer:latest .

# Docker run
docker-run:
	@echo "🐳 Running Docker container..."
	docker run --rm -v $(PWD):/workspace impact-analyzer:latest analyze

# GitLab CI local simulation
gitlab-ci-local:
	@echo "🦊 Running GitLab CI locally..."
	@if command -v gitlab-runner >/dev/null 2>&1; then \
		gitlab-runner exec docker setup; \
		gitlab-runner exec docker impact_analysis_mr; \
		gitlab-runner exec docker generate_report; \
	else \
		echo "❌ gitlab-runner not found. Install GitLab Runner to run CI locally."; \
	fi
