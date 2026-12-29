.PHONY: dev start

dev:
	uv run uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

start:
	uv run uvicorn api.main:app --host 0.0.0.0 --port 8000
