.PHONY: install test smoke regression login cart api allure clean lint help

BROWSER ?= chromium

help:
	@echo ""
	@echo "  install     Install deps + Playwright browsers"
	@echo "  test        Run full suite"
	@echo "  smoke       Run smoke tests"
	@echo "  regression  Run regression tests"
	@echo "  login       Run login tests"
	@echo "  cart        Run cart tests"
	@echo "  api         Run API tests only"
	@echo "  headed      Run suite in headed mode"
	@echo "  allure      Generate + open Allure report"
	@echo "  lint        Run flake8"
	@echo "  clean       Remove generated artifacts"
	@echo ""

install:
	pip install -r requirements.txt
	playwright install --with-deps $(BROWSER)

test:
	pytest

smoke:
	pytest -m smoke

regression:
	pytest -m regression

login:
	pytest -m login

cart:
	pytest -m cart

api:
	pytest tests/test_api_booker.py -v

headed:
	pytest --headed

allure:
	allure serve allure-results

lint:
	flake8 pages/ tests/ utils/ api/ conftest.py --max-line-length=100

clean:
	rm -rf reports/ logs/ allure-results/ allure-report/ .pytest_cache/
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
