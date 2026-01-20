.PHONY: help install install-dev clean test lint format run-eda run-data-collection

help:
	@echo "IndiaAQI-Forecast - Available Commands:"
	@echo "  make install           - Install production dependencies"
	@echo "  make install-dev       - Install development dependencies"
	@echo "  make clean             - Remove cache files and build artifacts"
	@echo "  make test              - Run tests"
	@echo "  make lint              - Run linters (flake8, pylint)"
	@echo "  make format            - Format code with black and isort"
	@echo "  make run-eda           - Run EDA analysis"
	@echo "  make run-data-collection - Run all data collection scripts"
	@echo "  make run-preprocessing - Run data preprocessing pipeline"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.coverage" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true

test:
	pytest tests/ -v --cov=scripts --cov-report=html --cov-report=term

lint:
	flake8 scripts/ --max-line-length=120
	pylint scripts/ --max-line-length=120

format:
	black scripts/ --line-length=120
	isort scripts/

run-eda:
	python scripts/eda/eda_analysis.py

run-data-collection:
	@echo "Running data collection scripts..."
	python scripts/data_collection/download_kaggle_data.py
	python scripts/data_collection/fetch_weather_data.py
	python scripts/data_collection/data_creation.py
	@echo "Data collection complete!"

run-preprocessing:
	@echo "Running preprocessing pipeline..."
	python scripts/preprocessing/clean_gov_data.py
	python scripts/preprocessing/combine_data.py
	@echo "Preprocessing complete!"

setup-env:
	cp .env.example .env
	@echo "Created .env file. Please add your API keys."

git-status:
	@git status --short

git-clean:
	git clean -fd
	git checkout -- .
