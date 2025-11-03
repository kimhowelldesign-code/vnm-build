# VetNearMe Content Optimization - Makefile
# Convenient commands for development

.PHONY: help setup install test run clean init-db init-pinecone

help:
	@echo "VetNearMe Content Optimization - Available Commands"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make setup        - Run full setup (venv + install + init)"
	@echo "  make install      - Install Python dependencies"
	@echo "  make init-db      - Initialize SQLAlchemy database"
	@echo "  make init-pinecone - Initialize Pinecone vector database"
	@echo ""
	@echo "Development:"
	@echo "  make run          - Start API server"
	@echo "  make test         - Run test suite"
	@echo "  make test-v       - Run tests with verbose output"
	@echo "  make lint         - Run code linting"
	@echo ""
	@echo "Cleaning:"
	@echo "  make clean        - Remove cache files and temp data"
	@echo "  make clean-db     - Remove local database"
	@echo ""

setup:
	@echo "Running automated setup..."
	python scripts/setup.py

install:
	@echo "Installing dependencies..."
	pip install -r requirements.txt

init-db:
	@echo "Initializing database..."
	python database/models.py

init-pinecone:
	@echo "Initializing Pinecone..."
	python database/init_pinecone.py

test:
	@echo "Running tests..."
	pytest tests/

test-v:
	@echo "Running tests (verbose)..."
	pytest tests/ -v

run:
	@echo "Starting API server..."
	uvicorn api.main:app --reload --host 0.0.0.0 --port 8080

lint:
	@echo "Running linting..."
	flake8 api/ database/ scripts/ --max-line-length=120

clean:
	@echo "Cleaning cache files..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@echo "✅ Cleaned!"

clean-db:
	@echo "Removing local database..."
	rm -f database/vetnearme.db
	@echo "✅ Database removed!"

venv:
	@echo "Creating virtual environment..."
	python -m venv venv
	@echo "✅ Virtual environment created!"
	@echo "Activate it with: source venv/bin/activate"
