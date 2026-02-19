from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import FeedbackEvent
from prompt_engineering_system.interfaces.api.deps import get_feedback_service
from prompt_engineering_system.main import create_app


class FakeFeedbackService:
    def __init__(self) -> None:
        self._item = FeedbackEvent(
            id=uuid4(),
            run_id=uuid4(),
            user_id="reviewer@example.com",
            rating=2,
            edit_distance=0.41,
            correction_text="More details needed",
            decision="revise",
            context_json={"failure_tags": ["incomplete"]},
            created_at=datetime.now(UTC),
        )

    def create_feedback(self, **kwargs):  # type: ignore[no-untyped-def]
        return FeedbackEvent(
            id=uuid4(),
            run_id=kwargs.get("run_id"),
            user_id=kwargs.get("user_id"),
            rating=kwargs.get("rating"),
            edit_distance=kwargs.get("edit_distance"),
            correction_text=kwargs.get("correction_text"),
            decision=kwargs.get("decision"),
            context_json=kwargs.get("context_json", {}),
            created_at=datetime.now(UTC),
        )

    def get_feedback(self, feedback_event_id):  # type: ignore[no-untyped-def]
        return self._item

    def list_feedback(self, **kwargs):  # type: ignore[no-untyped-def]
        return [self._item]


def test_create_feedback_event() -> None:
    app = create_app()
    app.dependency_overrides[get_feedback_service] = lambda: FakeFeedbackService()
    client = TestClient(app)

    response = client.post(
        "/feedback-events",
        json={
            "run_id": str(uuid4()),
            "user_id": "reviewer@example.com",
            "rating": 2,
            "decision": "revise",
            "failure_tags": ["incomplete"],
            "review_notes": "Needs stronger examples",
        },
    )

    assert response.status_code == 201
    assert response.json()["decision"] == "revise"


def test_list_feedback_events() -> None:
    app = create_app()
    app.dependency_overrides[get_feedback_service] = lambda: FakeFeedbackService()
    client = TestClient(app)

    response = client.get("/feedback-events")

    assert response.status_code == 200
    assert len(response.json()) == 1
