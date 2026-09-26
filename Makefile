.PHONY: install fmt lint typecheck test cov check serve demo

install:
	uv sync

fmt:
	uv run ruff format src tests
	uv run ruff check --fix src tests

lint:
	uv run ruff format --check src tests
	uv run ruff check src tests

typecheck:
	uv run mypy

test:
	uv run pytest -m "not clinical"

cov:
	uv run pytest -m "not clinical" --cov=dentrecon --cov-report=term-missing

check: lint typecheck test

serve:
	uv run uvicorn dentrecon.api.app:create_app --factory --reload

demo:
	uv run dentrecon demo
