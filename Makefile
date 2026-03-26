.PHONY: install test cov check format format-check

install:
	uv sync

test:
	uv run pytest

cov:
	uv run pytest --cov

check:
	uv run ruff check .

format:
	uv run ruff check --fix .
	uv run ruff format .

format-check:
	uv run ruff format --check .
