.PHONY: data embed calibrate eval test frontend run

data:
	python -m pipeline.01_prepare
	python -m pipeline.02_load_db

embed:
	python -m pipeline.03_embed

calibrate:
	python -m pipeline.04_calibrate

eval:
	python -m pipeline.05_evaluate
	python -m pipeline.06_report

test:
	python -m pytest -q -m "not live"

frontend:
	cd frontend && npm run build

run:
	python -m uvicorn backend.app.asgi:app --port 8080
