.PHONY: install lint format typecheck test check clean

install:            ## Install dependencies (incl. dev group) into .venv
	uv sync

lint:               ## Lint and check formatting
	uv run ruff check .
	uv run ruff format --check .

format:             ## Auto-fix lint issues and format
	uv run ruff check --fix .
	uv run ruff format .

typecheck:          ## Strict type check of the platform package
	uv run mypy

test:               ## Unit + component tests with coverage gate
	uv run pytest -m "not integration" --cov --cov-report=term-missing

check: lint typecheck test   ## Everything CI runs before the eval gate

clean:
	rm -rf .venv .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov
