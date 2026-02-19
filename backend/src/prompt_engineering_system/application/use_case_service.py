from uuid import UUID

from prompt_engineering_system.domain.entities import UseCase
from prompt_engineering_system.domain.repositories import UseCaseRepository


class UseCaseService:
    def __init__(self, repository: UseCaseRepository) -> None:
        self._repository = repository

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
        payload_constraints = constraints_json or {}
        return self._repository.create(
            name=name,
            domain=domain,
            objective=objective,
            constraints_json=payload_constraints,
            risk_tier=risk_tier,
            owner_team=owner_team,
        )

    def get_use_case(self, use_case_id: UUID) -> UseCase | None:
        return self._repository.get_by_id(use_case_id)

    def list_use_cases(self) -> list[UseCase]:
        return self._repository.list_all()

