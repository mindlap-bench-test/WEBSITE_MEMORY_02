.PHONY: install install-dev test run lint format clean

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

test:
	pytest -v --cov=app tests/

test-capture:
	pytest -v tests/test_page_capture.py

test-metadata:
	pytest -v tests/test_metadata_extractor.py

run:
	python run.py

lint:
	flake8 app/ tests/ run.py

format:
	black app/ tests/ run.py

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf htmlcov
	rm -f website_memory.db
