from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.entities import QualityDirective
from prompt_engineering_system.domain.repositories import (
    QualityDirectiveRepository,
    UseCaseRepository,
)


class QualityDirectiveService:
    def __init__(
        self,
        *,
        quality_directive_repository: QualityDirectiveRepository,
        use_case_repository: UseCaseRepository,
    ) -> None:
        self._quality_directive_repository = quality_directive_repository
        self._use_case_repository = use_case_repository

    def create_directive(
        self,
        *,
        use_case_id: UUID,
        name: str,
        version: int,
        metrics_json: list[dict[str, object]],
        decision_policy_json: dict[str, object],
        judge_config_json: dict[str, object],
        optimization_strategy_map_json: dict[str, list[str]],
    ) -> QualityDirective:
        if self._use_case_repository.get_by_id(use_case_id) is None:
            raise EntityNotFoundError("Use case not found")
        return self._quality_directive_repository.create(
            use_case_id=use_case_id,
            name=name,
            version=version,
            metrics_json=metrics_json,
            decision_policy_json=decision_policy_json,
            judge_config_json=judge_config_json,
            optimization_strategy_map_json=optimization_strategy_map_json,
        )

    def get_directive(self, directive_id: UUID) -> QualityDirective | None:
        return self._quality_directive_repository.get_by_id(directive_id)

    def list_directives(self, use_case_id: UUID) -> list[QualityDirective]:
        return self._quality_directive_repository.list_by_use_case(use_case_id)

