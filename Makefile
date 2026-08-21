.PHONY: install test lint format api dashboard demo

install:
	python -m pip install -e ".[dev]"
test:
	pytest
lint:
	ruff check . && mypy src/future_flow
format:
	ruff check --fix . && ruff format .
api:
	uvicorn future_flow.api.app:app --reload
dashboard:
	streamlit run src/future_flow/dashboard.py
demo:
	future-flow demo --steps 200

