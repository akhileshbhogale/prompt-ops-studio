from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import QualityDirective
from prompt_engineering_system.domain.repositories import QualityDirectiveRepository
from prompt_engineering_system.infrastructure.db.models import QualityDirectiveModel


def _to_entity(model: QualityDirectiveModel) -> QualityDirective:
    return QualityDirective(
        id=model.id,
        use_case_id=model.use_case_id,
        name=model.name,
        version=model.version,
        metrics_json=model.metrics_json,
        decision_policy_json=model.decision_policy_json,
        judge_config_json=model.judge_config_json,
        optimization_strategy_map_json=model.optimization_strategy_map_json,
        created_at=model.created_at,
    )


class SQLAlchemyQualityDirectiveRepository(QualityDirectiveRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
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
        model = QualityDirectiveModel(
            use_case_id=use_case_id,
            name=name,
            version=version,
            metrics_json=metrics_json,
            decision_policy_json=decision_policy_json,
            judge_config_json=judge_config_json,
            optimization_strategy_map_json=optimization_strategy_map_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, directive_id: UUID) -> QualityDirective | None:
        model = self._session.get(QualityDirectiveModel, directive_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_use_case(self, use_case_id: UUID) -> list[QualityDirective]:
        stmt = (
            select(QualityDirectiveModel)
            .where(QualityDirectiveModel.use_case_id == use_case_id)
            .order_by(QualityDirectiveModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

