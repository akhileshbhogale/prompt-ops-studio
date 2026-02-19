from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import EvalResult, EvaluationRun
from prompt_engineering_system.interfaces.api.deps import get_evaluation_service
from prompt_engineering_system.main import create_app


class FakeEvaluationService:
    def __init__(self) -> None:
        self._run = EvaluationRun(
            id=uuid4(),
            eval_suite_id=uuid4(),
            prompt_version_id=uuid4(),
            status="completed",
            summary_json={"overall_score": 1.0},
            created_at=datetime.now(UTC),
        )

    def run_evaluation(self, **kwargs):  # type: ignore[no-untyped-def]
        return self._run

    def get_evaluation_run(self, evaluation_run_id):  # type: ignore[no-untyped-def]
        return self._run

    def list_results(self, evaluation_run_id):  # type: ignore[no-untyped-def]
        return [
            EvalResult(
                id=uuid4(),
                run_id=uuid4(),
                evaluation_run_id=self._run.id,
                metric_name="contains",
                score=1.0,
                confidence=None,
                failure_tags=[],
                judge_trace_json={},
                created_at=datetime.now(UTC),
            )
        ]


def test_run_evaluation() -> None:
    app = create_app()
    app.dependency_overrides[get_evaluation_service] = lambda: FakeEvaluationService()
    client = TestClient(app)

    response = client.post(
        "/evaluations/run",
        json={
            "eval_suite_id": str(uuid4()),
            "prompt_version_id": str(uuid4()),
            "model_provider": "mock",
            "model_name": "mock-echo",
            "params_json": {},
        },
    )

    assert response.status_code == 201
    assert response.json()["status"] == "completed"

