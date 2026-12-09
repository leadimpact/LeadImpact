.PHONY: install db migrate seed dev test lint

install:
	uv sync

db:  ## Postgres 16 on localhost:5434
	docker compose up -d --wait db

migrate:
	uv run alembic upgrade head

seed: migrate
	uv run python -m seed

dev: db seed
	uv run uvicorn main:app --reload --port 8000

test: db  ## integration tests use a throwaway liu_test database
	uv run pytest

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy .
