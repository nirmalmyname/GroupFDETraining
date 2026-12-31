.PHONY: install dev-api dev-web dev-web-studio test lint format eval data check

install:          ## install backend + frontend dependencies
	cd backend && uv sync
	cd frontend && npm ci

dev-api:          ## FastAPI on http://127.0.0.1:8000 (docs at /docs)
	cd backend && uv run sdc-api

dev-web:          ## React dev server on http://127.0.0.1:5173
	cd frontend && npm run dev

dev-web-studio:   ## React dev server behind the SageMaker Studio Jupyter proxy
	cd frontend && VITE_BASE=/jupyterlab/default/proxy/absolute/5173/ npm run dev

lint:
	cd backend && uv run ruff check . && uv run ruff format --check .
	cd frontend && npm run typecheck

format:
	cd backend && uv run ruff format . && uv run ruff check --fix .

test:
	cd backend && uv run pytest
	cd frontend && npm test

data:             ## regenerate the synthetic data pack in data/ (deterministic)
	cd backend && uv run sdc-gen-data

eval:             ## offline eval over the golden set
	cd backend && uv run python evals/run_evals.py

check: lint test eval   ## everything CI runs
