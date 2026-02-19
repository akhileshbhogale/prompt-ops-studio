from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.interfaces.api.deps import get_prompt_workflow_service
from prompt_engineering_system.main import create_app


class FakePromptWorkflowService:
    def generate_prompt(self, **kwargs):  # type: ignore[no-untyped-def]
        return {
            "use_case_id": kwargs["use_case_id"],
            "prompt_spec_id": uuid4(),
            "prompt_version_id": uuid4(),
            "generated_template": "User Request: {{user_input}}",
            "generated_variables": ["user_input"],
        }

    def optimize_prompt(self, **kwargs):  # type: ignore[no-untyped-def]
        best_id = uuid4()
        return {
            "prompt_spec_id": kwargs["prompt_spec_id"],
            "best_prompt_version_id": best_id,
            "best_score": 0.9,
            "candidate_scores": {str(best_id): 0.9},
            "promoted": True,
            "promoted_prompt_version_id": best_id,
        }


def test_generate_prompt_workflow() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_workflow_service] = lambda: FakePromptWorkflowService()
    client = TestClient(app)

    response = client.post(
        "/workflows/generate-prompt",
        json={"use_case_id": str(uuid4())},
    )

    assert response.status_code == 201
    assert response.json()["generated_variables"] == ["user_input"]


def test_optimize_prompt_workflow() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_workflow_service] = lambda: FakePromptWorkflowService()
    client = TestClient(app)

    response = client.post(
        "/workflows/optimize-prompt",
        json={
            "prompt_spec_id": str(uuid4()),
            "eval_suite_id": str(uuid4()),
            "candidate_count": 2,
            "min_overall_score": 0.7,
        },
    )

    assert response.status_code == 200
    assert response.json()["promoted"] is True

