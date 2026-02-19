from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import UseCase
from prompt_engineering_system.domain.repositories import UseCaseRepository
from prompt_engineering_system.infrastructure.db.models import UseCaseModel


def _to_entity(model: UseCaseModel) -> UseCase:
    return UseCase(
        id=model.id,
        name=model.name,
        domain=model.domain,
        objective=model.objective,
        constraints_json=model.constraints_json,
        risk_tier=model.risk_tier,
        owner_team=model.owner_team,
        created_at=model.created_at,
    )


class SQLAlchemyUseCaseRepository(UseCaseRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        name: str,
        domain: str,
        objective: str,
        constraints_json: dict[str, object],
        risk_tier: str,
        owner_team: str | None,
    ) -> UseCase:
        model = UseCaseModel(
            name=name,
            domain=domain,
            objective=objective,
            constraints_json=constraints_json,
            risk_tier=risk_tier,
            owner_team=owner_team,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, use_case_id: UUID) -> UseCase | None:
        model = self._session.get(UseCaseModel, use_case_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_all(self) -> list[UseCase]:
        stmt = select(UseCaseModel).order_by(UseCaseModel.created_at.desc())
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

