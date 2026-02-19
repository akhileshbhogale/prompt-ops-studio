from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import UseCase
from prompt_engineering_system.interfaces.api.deps import get_use_case_service
from prompt_engineering_system.main import create_app


class FakeUseCaseService:
    def __init__(self) -> None:
        now = datetime.now(UTC)
        self._items: list[UseCase] = [
            UseCase(
                id=uuid4(),
                name="Coding Assistant",
                domain="coding",
                objective="Generate robust code with tests",
                constraints_json={},
                risk_tier="medium",
                owner_team="platform",
                created_at=now,
            )
        ]

    def create_use_case(
        self,
        *,
        name: str,
        domain: str,
        objective: str,
        constraints_json: dict[str, object] | None,
        risk_tier: str,
        owner_team: str | None,
    ) -> UseCase:
        item = UseCase(
            id=uuid4(),
            name=name,
            domain=domain,
            objective=objective,
            constraints_json=constraints_json or {},
            risk_tier=risk_tier,
            owner_team=owner_team,
            created_at=datetime.now(UTC),
        )
        self._items.append(item)
        return item

    def get_use_case(self, use_case_id):  # type: ignore[no-untyped-def]
        for item in self._items:
            if item.id == use_case_id:
                return item
        return None

    def list_use_cases(self) -> list[UseCase]:
        return self._items


def test_list_use_cases() -> None:
    app = create_app()
    fake_service = FakeUseCaseService()
    app.dependency_overrides[get_use_case_service] = lambda: fake_service
    client = TestClient(app)

    response = client.get("/use-cases")

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload, list)
    assert payload[0]["name"] == "Coding Assistant"

