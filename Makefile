.PHONY: install install-dev run test lint format clean help

help:
	@echo "Available targets:"
	@echo "  install        - Install dependencies"
	@echo "  install-dev    - Install development dependencies"
	@echo "  run            - Start the development server"
	@echo "  test           - Run tests"
	@echo "  lint           - Run linting checks"
	@echo "  format         - Format code with black"
	@echo "  clean          - Remove build artifacts and cache"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

run:
	python run.py

test:
	pytest

lint:
	flake8 app tests
	mypy app

format:
	black app tests run.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf *.db
	rm -rf build dist *.egg-info
