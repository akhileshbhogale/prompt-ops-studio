from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import ReviewQueueItem
from prompt_engineering_system.interfaces.api.deps import get_hitl_service
from prompt_engineering_system.main import create_app


class FakeHITLService:
    def get_review_queue(self, *, min_score: float, limit: int):  # type: ignore[no-untyped-def]
        return [
            ReviewQueueItem(
                run_id=uuid4(),
                prompt_version_id=uuid4(),
                metric_name="overall",
                score=min_score - 0.01,
                failure_tags=["low_quality"],
                input_payload_json={"user_input": "sample"},
                output_text="weak output",
                created_at=datetime.now(UTC),
            )
        ]

    def optimize_from_feedback(self, **kwargs):  # type: ignore[no-untyped-def]
        best_id = uuid4()
        return {
            "prompt_spec_id": kwargs["prompt_spec_id"],
            "best_prompt_version_id": best_id,
            "best_score": 0.88,
            "candidate_scores": {str(best_id): 0.88},
            "promoted": True,
            "promoted_prompt_version_id": best_id,
            "feedback_count": 5,
            "negative_feedback_count": 3,
            "applied_min_overall_score": 0.62,
        }


def test_get_review_queue() -> None:
    app = create_app()
    app.dependency_overrides[get_hitl_service] = lambda: FakeHITLService()
    client = TestClient(app)

    response = client.get("/hitl/review-queue?min_score=0.75&limit=10")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_optimize_from_feedback() -> None:
    app = create_app()
    app.dependency_overrides[get_hitl_service] = lambda: FakeHITLService()
    client = TestClient(app)

    response = client.post(
        "/hitl/optimize-from-feedback",
        json={
            "prompt_spec_id": str(uuid4()),
            "eval_suite_id": str(uuid4()),
            "candidate_count": 2,
            "params_json": {},
        },
    )

    assert response.status_code == 200
    assert response.json()["promoted"] is True
