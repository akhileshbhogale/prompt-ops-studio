from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.entities import EvalSuite
from prompt_engineering_system.domain.repositories import EvalSuiteRepository, UseCaseRepository


class EvalSuiteService:
    def __init__(
        self,
        *,
        eval_suite_repository: EvalSuiteRepository,
        use_case_repository: UseCaseRepository,
    ) -> None:
        self._eval_suite_repository = eval_suite_repository
        self._use_case_repository = use_case_repository

    def create_eval_suite(
        self,
        *,
        use_case_id: UUID,
        name: str,
        dataset_ref: str,
        cases_json: list[dict[str, object]] | None,
        metric_defs_json: list[dict[str, object]] | None,
        judge_config_json: dict[str, object] | None,
    ) -> EvalSuite:
        if self._use_case_repository.get_by_id(use_case_id) is None:
            raise EntityNotFoundError("Use case not found")
        return self._eval_suite_repository.create(
            use_case_id=use_case_id,
            name=name,
            dataset_ref=dataset_ref,
            cases_json=cases_json or [],
            metric_defs_json=metric_defs_json or [],
            judge_config_json=judge_config_json or {},
        )

    def get_eval_suite(self, eval_suite_id: UUID) -> EvalSuite | None:
        return self._eval_suite_repository.get_by_id(eval_suite_id)

    def list_eval_suites(self, use_case_id: UUID) -> list[EvalSuite]:
        return self._eval_suite_repository.list_by_use_case(use_case_id)

