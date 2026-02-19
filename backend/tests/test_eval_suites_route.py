from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import EvalSuite
from prompt_engineering_system.interfaces.api.deps import get_eval_suite_service
from prompt_engineering_system.main import create_app


class FakeEvalSuiteService:
    def create_eval_suite(self, **kwargs):  # type: ignore[no-untyped-def]
        return EvalSuite(
            id=uuid4(),
            use_case_id=kwargs["use_case_id"],
            name=kwargs["name"],
            dataset_ref=kwargs["dataset_ref"],
            cases_json=kwargs["cases_json"],
            metric_defs_json=kwargs["metric_defs_json"],
            judge_config_json=kwargs["judge_config_json"],
            created_at=datetime.now(UTC),
        )

    def get_eval_suite(self, eval_suite_id):  # type: ignore[no-untyped-def]
        return None

    def list_eval_suites(self, use_case_id):  # type: ignore[no-untyped-def]
        return []


def test_create_eval_suite() -> None:
    app = create_app()
    app.dependency_overrides[get_eval_suite_service] = lambda: FakeEvalSuiteService()
    client = TestClient(app)

    response = client.post(
        "/eval-suites",
        json={
            "use_case_id": str(uuid4()),
            "name": "baseline-suite",
            "dataset_ref": "inline:v1",
            "cases_json": [{"inputs": {"topic": "rag"}, "expected_output": "rag"}],
            "metric_defs_json": [{"name": "contains"}],
            "judge_config_json": {},
        },
    )

    assert response.status_code == 201
    assert response.json()["name"] == "baseline-suite"

