from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.interfaces.api.deps import get_workspace_service
from prompt_engineering_system.main import create_app


class FakeWorkspaceService:
    def get_workspace(self, use_case_id):  # type: ignore[no-untyped-def]
        now = datetime.now(UTC)
        prompt_spec_id = uuid4()
        prompt_version_id = uuid4()
        eval_suite_id = uuid4()
        evaluation_run_id = uuid4()
        model_run_id = uuid4()
        return {
            "use_case": {
                "id": use_case_id,
                "name": "Coding Assistant",
                "domain": "coding",
                "objective": "Generate robust code",
                "constraints_json": {},
                "risk_tier": "medium",
                "owner_team": "platform",
                "created_at": now,
            },
            "latest_prompt_spec": {
                "id": prompt_spec_id,
                "use_case_id": use_case_id,
                "output_schema_id": None,
                "created_at": now,
            },
            "latest_prompt_version": {
                "id": prompt_version_id,
                "prompt_spec_id": prompt_spec_id,
                "semantic_version": "1.2.0",
                "status": "promoted",
                "created_at": now,
            },
            "latest_model_run": {
                "id": model_run_id,
                "prompt_version_id": prompt_version_id,
                "model_provider": "mock",
                "model_name": "mock-echo",
                "input_payload_json": {"topic": "agents"},
                "output_text": "sample output",
                "created_at": now,
            },
            "latest_eval_suite": {
                "id": eval_suite_id,
                "use_case_id": use_case_id,
                "name": "baseline",
                "created_at": now,
            },
            "latest_evaluation_run": {
                "id": evaluation_run_id,
                "eval_suite_id": eval_suite_id,
                "prompt_version_id": prompt_version_id,
                "status": "completed",
                "summary_json": {"overall_score": 0.84},
                "created_at": now,
            },
            "review_queue_size": 3,
            "feedback_summary": {
                "total": 10,
                "approve": 6,
                "revise": 2,
                "reject": 1,
                "escalate": 1,
            },
        }


def test_get_use_case_workspace() -> None:
    app = create_app()
    app.dependency_overrides[get_workspace_service] = lambda: FakeWorkspaceService()
    client = TestClient(app)

    response = client.get(f"/use-cases/{uuid4()}/workspace")

    assert response.status_code == 200
    payload = response.json()
    assert payload["latest_prompt_version"]["status"] == "promoted"
    assert payload["feedback_summary"]["total"] == 10
