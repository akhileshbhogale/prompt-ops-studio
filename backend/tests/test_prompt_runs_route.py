from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.application.errors import ExternalServiceError
from prompt_engineering_system.domain.entities import ModelRun
from prompt_engineering_system.interfaces.api.deps import get_prompt_run_service
from prompt_engineering_system.main import create_app


class FakePromptRunService:
    def __init__(self) -> None:
        self._run = ModelRun(
            id=uuid4(),
            prompt_version_id=uuid4(),
            model_provider="mock",
            model_name="mock-echo",
            params_json={},
            input_payload_json={"topic": "agents"},
            input_hash="abc123",
            output_text="mock output",
            tokens_in=10,
            tokens_out=12,
            latency_ms=4,
            cost_usd=0.0,
            created_at=datetime.now(UTC),
        )

    def execute_prompt_run(self, **kwargs):  # type: ignore[no-untyped-def]
        if kwargs.get("model_provider") == "unsupported":
            raise ExternalServiceError("Unsupported model provider")
        return self._run

    def get_model_run(self, model_run_id):  # type: ignore[no-untyped-def]
        return self._run

    def list_model_runs(self, prompt_version_id):  # type: ignore[no-untyped-def]
        return [self._run]


def test_execute_prompt_run() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_run_service] = lambda: FakePromptRunService()
    client = TestClient(app)

    response = client.post(
        "/prompt-runs/execute",
        json={
            "prompt_version_id": str(uuid4()),
            "inputs": {"topic": "agents"},
            "model_provider": "mock",
            "model_name": "mock-echo",
            "params_json": {},
        },
    )

    assert response.status_code == 201
    assert response.json()["model_provider"] == "mock"


def test_execute_prompt_run_unsupported_provider() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_run_service] = lambda: FakePromptRunService()
    client = TestClient(app)

    response = client.post(
        "/prompt-runs/execute",
        json={
            "prompt_version_id": str(uuid4()),
            "inputs": {"topic": "agents"},
            "model_provider": "unsupported",
            "params_json": {},
        },
    )

    assert response.status_code == 502
