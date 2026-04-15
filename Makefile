.PHONY: init clean test build run help

UV = uv

init:
	$(UV) sync --frozen --all-extras

clean:
	rm -rf build/ dist/ __pycache__/ .pytest_cache/ *.egg-info/
	find . -name "__pycache__" -type d -exec rm -rf {} +
	find . -name "*.pyc" -delete

test:
	uv run pytest tests/

build:
	uv run pyinstaller rss_to_telegram_bot.spec

run:
	$(UV) run -m rss_to_telegram

help:
	@echo "Available commands:"
	@echo "  make init   - Install dependencies (incl. dev extras) using uv"
	@echo "  make clean  - Remove build artifacts and cache files"
	@echo "  make test   - Run tests"
	@echo "  make build  - Build executable using PyInstaller"
	@echo "  make run    - Run the application"
