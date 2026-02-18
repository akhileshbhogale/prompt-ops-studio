.PHONY: install lint test run compose-up compose-down

install:
	pip install -e .[dev]

lint:
	ruff check src tests
	mypy src

test:
	pytest -q

run:
	uvicorn prompt_engineering_system.main:app --host 0.0.0.0 --port 8000 --reload

compose-up:
	docker compose up --build

compose-down:
	docker compose down -v

