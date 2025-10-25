# Makefile for Kasparro Agentic FB Analyst

.PHONY: install test run clean

install:
	pip install -r requirements.txt

test:
	pytest tests/ -v

run:
	python src/run.py "Analyze ROAS drop in last 7 days"

clean:
	rm -rf reports/* logs/* __pycache__ .pytest_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +

lint:
	flake8 src/ --max-line-length=120
