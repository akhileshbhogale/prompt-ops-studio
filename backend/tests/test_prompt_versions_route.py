from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

from prompt_engineering_system.application.errors import ValidationError
from prompt_engineering_system.domain.entities import PromptVersion
from prompt_engineering_system.interfaces.api.deps import get_prompt_version_service
from prompt_engineering_system.main import create_app


class FakePromptVersionService:
    def __init__(self) -> None:
        self._version = PromptVersion(
            id=uuid4(),
            prompt_spec_id=uuid4(),
            semantic_version="1.0.0",
            text_template="Summarize {{topic}} for {{audience}}",
            variables=["audience", "topic"],
            parent_version_id=None,
            mutation_metadata={},
            status="draft",
            created_at=datetime.now(UTC),
        )

    def create_prompt_version(self, **kwargs):  # type: ignore[no-untyped-def]
        return self._version

    def get_prompt_version(self, prompt_version_id):  # type: ignore[no-untyped-def]
        return self._version

    def list_prompt_versions(self, prompt_spec_id):  # type: ignore[no-untyped-def]
        return [self._version]

    def render_prompt(self, *, prompt_version_id, inputs):  # type: ignore[no-untyped-def]
        if "topic" not in inputs or "audience" not in inputs:
            raise ValidationError("Missing required variables")
        return f"Summarize {inputs['topic']} for {inputs['audience']}"

    def validate_structured_output(  # type: ignore[no-untyped-def]
        self,
        *,
        prompt_version_id,
        output_payload,
    ):
        if "summary" not in output_payload:
            raise ValidationError("summary is required")

    def update_prompt_version_status(self, *, prompt_version_id, status):  # type: ignore[no-untyped-def]
        if status not in {"draft", "candidate", "promoted", "archived"}:
            raise ValidationError("Invalid status")
        return PromptVersion(
            id=self._version.id,
            prompt_spec_id=self._version.prompt_spec_id,
            semantic_version=self._version.semantic_version,
            text_template=self._version.text_template,
            variables=self._version.variables,
            parent_version_id=self._version.parent_version_id,
            mutation_metadata=self._version.mutation_metadata,
            status=status,
            created_at=self._version.created_at,
        )


def test_render_prompt_success() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_version_service] = lambda: FakePromptVersionService()
    client = TestClient(app)

    response = client.post(
        f"/prompt-versions/{uuid4()}/render",
        json={"inputs": {"topic": "RAG", "audience": "engineers"}},
    )

    assert response.status_code == 200
    assert "Summarize RAG for engineers" in response.json()["rendered_prompt"]


def test_validate_output_failure() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_version_service] = lambda: FakePromptVersionService()
    client = TestClient(app)

    response = client.post(
        f"/prompt-versions/{uuid4()}/validate-output",
        json={"output_payload": {"title": "missing summary"}},
    )

    assert response.status_code == 400


def test_update_prompt_version_status() -> None:
    app = create_app()
    app.dependency_overrides[get_prompt_version_service] = lambda: FakePromptVersionService()
    client = TestClient(app)

    response = client.patch(
        f"/prompt-versions/{uuid4()}/status",
        json={"status": "promoted"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "promoted"
