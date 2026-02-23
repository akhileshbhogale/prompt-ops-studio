from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.entities import QualityInputSet
from prompt_engineering_system.domain.repositories import (
    QualityInputSetRepository,
    UseCaseRepository,
)


class QualityInputSetService:
    def __init__(
        self,
        *,
        quality_input_set_repository: QualityInputSetRepository,
        use_case_repository: UseCaseRepository,
    ) -> None:
        self._quality_input_set_repository = quality_input_set_repository
        self._use_case_repository = use_case_repository

    def create_input_set(
        self,
        *,
        use_case_id: UUID,
        name: str,
        version: int,
        inputs_json: list[dict[str, object]],
    ) -> QualityInputSet:
        if self._use_case_repository.get_by_id(use_case_id) is None:
            raise EntityNotFoundError("Use case not found")
        return self._quality_input_set_repository.create(
            use_case_id=use_case_id,
            name=name,
            version=version,
            inputs_json=inputs_json,
        )

    def get_input_set(self, input_set_id: UUID) -> QualityInputSet | None:
        return self._quality_input_set_repository.get_by_id(input_set_id)

    def list_input_sets(self, use_case_id: UUID) -> list[QualityInputSet]:
        return self._quality_input_set_repository.list_by_use_case(use_case_id)

