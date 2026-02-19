from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.domain.entities import OutputSchema
from prompt_engineering_system.interfaces.api.deps import get_output_schema_service
from prompt_engineering_system.main import create_app


class FakeOutputSchemaService:
    def create_output_schema(
        self,
        *,
        name: str,
        version: str,
        schema_json: dict[str, object],
    ) -> OutputSchema:
        return OutputSchema(
            id=uuid4(),
            name=name,
            version=version,
            schema_json=schema_json,
            created_at=datetime.now(UTC),
        )

    def get_output_schema(self, output_schema_id):  # type: ignore[no-untyped-def]
        return None

    def list_output_schemas(self) -> list[OutputSchema]:
        return []


def test_create_output_schema() -> None:
    app = create_app()
    app.dependency_overrides[get_output_schema_service] = lambda: FakeOutputSchemaService()
    client = TestClient(app)

    response = client.post(
        "/output-schemas",
        json={
            "name": "summary-contract",
            "version": "1.0.0",
            "schema_json": {
                "type": "object",
                "properties": {"summary": {"type": "string"}},
                "required": ["summary"],
            },
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["name"] == "summary-contract"
    assert payload["version"] == "1.0.0"

