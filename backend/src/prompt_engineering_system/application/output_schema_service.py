from uuid import UUID

from jsonschema.validators import Draft202012Validator

from prompt_engineering_system.application.errors import ValidationError
from prompt_engineering_system.domain.entities import OutputSchema
from prompt_engineering_system.domain.repositories import OutputSchemaRepository


class OutputSchemaService:
    def __init__(self, repository: OutputSchemaRepository) -> None:
        self._repository = repository

    def create_output_schema(
        self,
        *,
        name: str,
        version: str,
        schema_json: dict[str, object],
    ) -> OutputSchema:
        try:
            Draft202012Validator.check_schema(schema_json)
        except Exception as exc:  # noqa: BLE001
            raise ValidationError(f"Invalid JSON schema: {exc}") from exc
        return self._repository.create(name=name, version=version, schema_json=schema_json)

    def get_output_schema(self, output_schema_id: UUID) -> OutputSchema | None:
        return self._repository.get_by_id(output_schema_id)

    def list_output_schemas(self) -> list[OutputSchema]:
        return self._repository.list_all()

