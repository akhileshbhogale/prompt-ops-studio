.PHONY: install lint test run compose-up compose-down newman-test newman-report

install:
	pip install -e backend/[dev]
	cd frontend && npm install

lint:
	ruff check backend/src backend/tests
	mypy backend/src

test:
	pytest -q backend/tests

run:
	uvicorn prompt_engineering_system.main:app --host 0.0.0.0 --port 8000 --reload --app-dir backend/src

run-frontend:
	cd frontend && npm run dev

compose-up:
	docker compose up --build

compose-down:
	docker compose down -v

newman-test:
	newman run docs/postman/prompt-engineering-system.postman_collection.json --env-var baseUrl=http://localhost:8000

newman-report:
	newman run docs/postman/prompt-engineering-system.postman_collection.json --env-var baseUrl=http://localhost:8000 -r cli,htmlextra --reporter-htmlextra-export newman-report.html
