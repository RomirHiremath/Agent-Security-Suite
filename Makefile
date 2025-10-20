# AgenticSentryKit Makefile

.PHONY: help install fmt lint test bench docs-serve sbom examples build release clean

help: ## Show this help message
	@echo "AgenticSentryKit - Enterprise-friendly agent testing toolkit"
	@echo ""
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install the package in development mode
	pip install -e ".[dev]"

install-all: ## Install with all extras
	pip install -e ".[dev,openai_agents,langchain,autogen,crewai,strands,docs]"

fmt: ## Format code with black and isort
	black agentic_sentrykit/ tests/ examples/
	isort agentic_sentrykit/ tests/ examples/

lint: ## Run linting with ruff
	ruff check agentic_sentrykit/ tests/ examples/
	ruff format --check agentic_sentrykit/ tests/ examples/

test: ## Run tests
	pytest -v

test-cov: ## Run tests with coverage
	pytest --cov=agentic_sentrykit --cov-report=html --cov-report=term

bench: ## Run benchmark scenarios
	python -m agentic_sentrykit.cli bench --suite core --out bench_out/

docs-serve: ## Serve documentation locally
	mkdocs serve -a 0.0.0.0:8000

docs-build: ## Build documentation
	mkdocs build

sbom: ## Generate Software Bill of Materials
	cyclonedx-bom -o sbom.json

examples: ## Run all quickstart examples
	python examples/openai_agents_quickstart.py
	python examples/langchain_quickstart.py
	python examples/autogen_quickstart.py
	python examples/crewai_quickstart.py
	python examples/strands_quickstart.py

demo: ## Run demo with sample data
	python -m agentic_sentrykit.cli init
	python -m agentic_sentrykit.cli run -c policy.yaml -i examples/run_sample.json -o demo_out/ --format html,json,sarif,junit

build: ## Build package
	python -m build

release: ## Build and release to PyPI (requires proper setup)
	python -m build
	twine upload dist/*

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf bench_out/
	rm -rf demo_out/
	rm -rf out/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

ci: ## Run CI pipeline locally
	$(MAKE) lint
	$(MAKE) test
	$(MAKE) bench
	$(MAKE) demo

quickstart: ## Quick start guide
	@echo "🚀 AgenticSentryKit Quick Start"
	@echo "================================"
	@echo ""
	@echo "1. Install:"
	@echo "   make install"
	@echo ""
	@echo "2. Initialize policy:"
	@echo "   ask init"
	@echo ""
	@echo "3. Run demo:"
	@echo "   make demo"
	@echo ""
	@echo "4. View report:"
	@echo "   open demo_out/report.html"
	@echo ""
	@echo "5. Run examples:"
	@echo "   make examples"