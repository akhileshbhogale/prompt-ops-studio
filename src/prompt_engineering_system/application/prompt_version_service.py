import re
from uuid import UUID

from jsonschema import ValidationError as JsonSchemaValidationError
from jsonschema.validators import Draft202012Validator

from prompt_engineering_system.application.errors import EntityNotFoundError, ValidationError
from prompt_engineering_system.domain.entities import PromptVersion
from prompt_engineering_system.domain.repositories import (
    OutputSchemaRepository,
    PromptSpecRepository,
    PromptVersionRepository,
)

_PLACEHOLDER_PATTERN = re.compile(r"\{\{([a-zA-Z_][a-zA-Z0-9_]*)\}\}")
_ALLOWED_STATUSES = {"draft", "candidate", "promoted", "archived"}


class PromptVersionService:
    def __init__(
        self,
        *,
        prompt_version_repository: PromptVersionRepository,
        prompt_spec_repository: PromptSpecRepository,
        output_schema_repository: OutputSchemaRepository,
    ) -> None:
        self._prompt_version_repository = prompt_version_repository
        self._prompt_spec_repository = prompt_spec_repository
        self._output_schema_repository = output_schema_repository

    def create_prompt_version(
        self,
        *,
        prompt_spec_id: UUID,
        semantic_version: str,
        text_template: str,
        variables: list[str] | None,
        parent_version_id: UUID | None,
        mutation_metadata: dict[str, object] | None,
        status: str,
    ) -> PromptVersion:
        if status not in _ALLOWED_STATUSES:
            raise ValidationError(
                f"Invalid prompt version status '{status}'. "
                f"Allowed values: {', '.join(sorted(_ALLOWED_STATUSES))}"
            )
        if self._prompt_spec_repository.get_by_id(prompt_spec_id) is None:
            raise EntityNotFoundError("Prompt spec not found")
        extracted = self._extract_variables(text_template)
        expected = sorted(set(variables if variables is not None else extracted))
        if sorted(set(extracted)) != expected:
            raise ValidationError("Declared variables must exactly match template placeholders")
        if (
            parent_version_id is not None
            and self._prompt_version_repository.get_by_id(parent_version_id) is None
        ):
            raise EntityNotFoundError("Parent prompt version not found")
        return self._prompt_version_repository.create(
            prompt_spec_id=prompt_spec_id,
            semantic_version=semantic_version,
            text_template=text_template,
            variables=expected,
            parent_version_id=parent_version_id,
            mutation_metadata=mutation_metadata or {},
            status=status,
        )

    def get_prompt_version(self, prompt_version_id: UUID) -> PromptVersion | None:
        return self._prompt_version_repository.get_by_id(prompt_version_id)

    def list_prompt_versions(self, prompt_spec_id: UUID) -> list[PromptVersion]:
        return self._prompt_version_repository.list_by_prompt_spec(prompt_spec_id)

    def get_latest_prompt_version(self, prompt_spec_id: UUID) -> PromptVersion | None:
        return self._prompt_version_repository.get_latest_by_prompt_spec(prompt_spec_id)

    def update_prompt_version_status(
        self,
        *,
        prompt_version_id: UUID,
        status: str,
    ) -> PromptVersion:
        if status not in _ALLOWED_STATUSES:
            raise ValidationError(
                f"Invalid prompt version status '{status}'. "
                f"Allowed values: {', '.join(sorted(_ALLOWED_STATUSES))}"
            )
        updated = self._prompt_version_repository.update_status(
            prompt_version_id=prompt_version_id,
            status=status,
        )
        if updated is None:
            raise EntityNotFoundError("Prompt version not found")
        return updated

    def render_prompt(self, *, prompt_version_id: UUID, inputs: dict[str, object]) -> str:
        version = self._prompt_version_repository.get_by_id(prompt_version_id)
        if version is None:
            raise EntityNotFoundError("Prompt version not found")
        missing = [name for name in version.variables if name not in inputs]
        extras = [name for name in inputs if name not in version.variables]
        if missing:
            raise ValidationError(f"Missing required variables: {', '.join(sorted(missing))}")
        if extras:
            raise ValidationError(f"Unexpected variables provided: {', '.join(sorted(extras))}")
        rendered = version.text_template
        for key in version.variables:
            rendered = rendered.replace(f"{{{{{key}}}}}", str(inputs[key]))
        return rendered

    def validate_structured_output(
        self,
        *,
        prompt_version_id: UUID,
        output_payload: dict[str, object],
    ) -> None:
        version = self._prompt_version_repository.get_by_id(prompt_version_id)
        if version is None:
            raise EntityNotFoundError("Prompt version not found")
        prompt_spec = self._prompt_spec_repository.get_by_id(version.prompt_spec_id)
        if prompt_spec is None:
            raise EntityNotFoundError("Prompt spec not found")
        if prompt_spec.output_schema_id is None:
            raise ValidationError("Prompt spec has no output schema linked")
        output_schema = self._output_schema_repository.get_by_id(
            prompt_spec.output_schema_id,
        )
        if output_schema is None:
            raise EntityNotFoundError("Output schema not found")
        validator = Draft202012Validator(output_schema.schema_json)
        try:
            validator.validate(output_payload)
        except JsonSchemaValidationError as exc:
            raise ValidationError(f"Structured output validation failed: {exc.message}") from exc

    @staticmethod
    def _extract_variables(text_template: str) -> list[str]:
        return sorted(set(_PLACEHOLDER_PATTERN.findall(text_template)))
