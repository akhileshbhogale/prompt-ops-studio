from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import EvalResult
from prompt_engineering_system.domain.repositories import EvalResultRepository
from prompt_engineering_system.infrastructure.db.models import EvalResultModel


def _to_entity(model: EvalResultModel) -> EvalResult:
    return EvalResult(
        id=model.id,
        run_id=model.run_id,
        evaluation_run_id=model.evaluation_run_id,
        metric_name=model.metric_name,
        score=float(model.score),
        confidence=float(model.confidence) if model.confidence is not None else None,
        failure_tags=model.failure_tags,
        judge_trace_json=model.judge_trace_json,
        created_at=model.created_at,
    )


class SQLAlchemyEvalResultRepository(EvalResultRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        run_id: UUID,
        evaluation_run_id: UUID | None,
        metric_name: str,
        score: float,
        confidence: float | None,
        failure_tags: list[str],
        judge_trace_json: dict[str, object],
    ) -> EvalResult:
        model = EvalResultModel(
            run_id=run_id,
            evaluation_run_id=evaluation_run_id,
            metric_name=metric_name,
            score=score,
            confidence=confidence,
            failure_tags=failure_tags,
            judge_trace_json=judge_trace_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def list_by_evaluation_run(self, evaluation_run_id: UUID) -> list[EvalResult]:
        stmt = (
            select(EvalResultModel)
            .where(EvalResultModel.evaluation_run_id == evaluation_run_id)
            .order_by(EvalResultModel.created_at.asc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

