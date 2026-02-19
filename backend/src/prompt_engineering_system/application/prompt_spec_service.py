from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.entities import PromptSpec
from prompt_engineering_system.domain.repositories import (
    OutputSchemaRepository,
    PromptSpecRepository,
    UseCaseRepository,
)


class PromptSpecService:
    def __init__(
        self,
        *,
        prompt_spec_repository: PromptSpecRepository,
        use_case_repository: UseCaseRepository,
        output_schema_repository: OutputSchemaRepository,
    ) -> None:
        self._prompt_spec_repository = prompt_spec_repository
        self._use_case_repository = use_case_repository
        self._output_schema_repository = output_schema_repository

    def create_prompt_spec(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
        instruction_blocks: list[dict[str, object]],
        tool_policy: dict[str, object] | None,
        rag_policy: dict[str, object] | None,
    ) -> PromptSpec:
        if self._use_case_repository.get_by_id(use_case_id) is None:
            raise EntityNotFoundError("Use case not found")
        if (
            output_schema_id is not None
            and self._output_schema_repository.get_by_id(output_schema_id) is None
        ):
            raise EntityNotFoundError("Output schema not found")
        return self._prompt_spec_repository.create(
            use_case_id=use_case_id,
            schema_id=schema_id,
            output_schema_id=output_schema_id,
            instruction_blocks=instruction_blocks,
            tool_policy=tool_policy or {},
            rag_policy=rag_policy or {},
        )

    def get_prompt_spec(self, prompt_spec_id: UUID) -> PromptSpec | None:
        return self._prompt_spec_repository.get_by_id(prompt_spec_id)

    def list_prompt_specs(self, use_case_id: UUID) -> list[PromptSpec]:
        return self._prompt_spec_repository.list_by_use_case(use_case_id)
