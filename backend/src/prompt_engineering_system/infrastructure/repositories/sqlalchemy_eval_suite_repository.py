from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import EvalSuite
from prompt_engineering_system.domain.repositories import EvalSuiteRepository
from prompt_engineering_system.infrastructure.db.models import EvalSuiteModel


def _to_entity(model: EvalSuiteModel) -> EvalSuite:
    return EvalSuite(
        id=model.id,
        use_case_id=model.use_case_id,
        name=model.name,
        dataset_ref=model.dataset_ref,
        cases_json=model.cases_json,
        metric_defs_json=model.metric_defs_json,
        judge_config_json=model.judge_config_json,
        created_at=model.created_at,
    )


class SQLAlchemyEvalSuiteRepository(EvalSuiteRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        use_case_id: UUID,
        name: str,
        dataset_ref: str,
        cases_json: list[dict[str, object]],
        metric_defs_json: list[dict[str, object]],
        judge_config_json: dict[str, object],
    ) -> EvalSuite:
        model = EvalSuiteModel(
            use_case_id=use_case_id,
            name=name,
            dataset_ref=dataset_ref,
            cases_json=cases_json,
            metric_defs_json=metric_defs_json,
            judge_config_json=judge_config_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, eval_suite_id: UUID) -> EvalSuite | None:
        model = self._session.get(EvalSuiteModel, eval_suite_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_use_case(self, use_case_id: UUID) -> list[EvalSuite]:
        stmt = (
            select(EvalSuiteModel)
            .where(EvalSuiteModel.use_case_id == use_case_id)
            .order_by(EvalSuiteModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

