from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import EvaluationRun
from prompt_engineering_system.domain.repositories import EvaluationRunRepository
from prompt_engineering_system.infrastructure.db.models import EvaluationRunModel


def _to_entity(model: EvaluationRunModel) -> EvaluationRun:
    return EvaluationRun(
        id=model.id,
        eval_suite_id=model.eval_suite_id,
        prompt_version_id=model.prompt_version_id,
        status=model.status,
        summary_json=model.summary_json,
        created_at=model.created_at,
    )


class SQLAlchemyEvaluationRunRepository(EvaluationRunRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        eval_suite_id: UUID,
        prompt_version_id: UUID,
        status: str,
        summary_json: dict[str, object],
    ) -> EvaluationRun:
        model = EvaluationRunModel(
            eval_suite_id=eval_suite_id,
            prompt_version_id=prompt_version_id,
            status=status,
            summary_json=summary_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, evaluation_run_id: UUID) -> EvaluationRun | None:
        model = self._session.get(EvaluationRunModel, evaluation_run_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_eval_suite(self, eval_suite_id: UUID) -> list[EvaluationRun]:
        stmt = (
            select(EvaluationRunModel)
            .where(EvaluationRunModel.eval_suite_id == eval_suite_id)
            .order_by(EvaluationRunModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

    def update_summary(
        self,
        *,
        evaluation_run_id: UUID,
        status: str,
        summary_json: dict[str, object],
    ) -> EvaluationRun | None:
        model = self._session.get(EvaluationRunModel, evaluation_run_id)
        if model is None:
            return None
        model.status = status
        model.summary_json = summary_json
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

