.PHONY: dev start

dev:
	uv run uvicorn api.main:app --reload --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log --limit-concurrency 64

start:
	uv run uvicorn api.main:app --host 127.0.0.1 --port 8000 --no-proxy-headers --no-access-log --limit-concurrency 64
