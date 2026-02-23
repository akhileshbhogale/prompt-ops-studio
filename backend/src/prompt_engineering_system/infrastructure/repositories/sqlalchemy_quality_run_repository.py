from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import QualityRun
from prompt_engineering_system.domain.repositories import QualityRunRepository
from prompt_engineering_system.infrastructure.db.models import QualityRunModel


def _to_entity(model: QualityRunModel) -> QualityRun:
    return QualityRun(
        id=model.id,
        use_case_id=model.use_case_id,
        prompt_spec_id=model.prompt_spec_id,
        prompt_version_id=model.prompt_version_id,
        directive_id=model.directive_id,
        input_set_id=model.input_set_id,
        eval_suite_id=model.eval_suite_id,
        evaluation_run_id=model.evaluation_run_id,
        status=model.status,
        baseline_summary_json=model.baseline_summary_json,
        recommendation=model.recommendation,
        created_at=model.created_at,
    )


class SQLAlchemyQualityRunRepository(QualityRunRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        use_case_id: UUID,
        prompt_spec_id: UUID,
        prompt_version_id: UUID,
        directive_id: UUID,
        input_set_id: UUID,
        eval_suite_id: UUID | None,
        evaluation_run_id: UUID | None,
        status: str,
        baseline_summary_json: dict[str, object],
        recommendation: str,
    ) -> QualityRun:
        model = QualityRunModel(
            use_case_id=use_case_id,
            prompt_spec_id=prompt_spec_id,
            prompt_version_id=prompt_version_id,
            directive_id=directive_id,
            input_set_id=input_set_id,
            eval_suite_id=eval_suite_id,
            evaluation_run_id=evaluation_run_id,
            status=status,
            baseline_summary_json=baseline_summary_json,
            recommendation=recommendation,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, quality_run_id: UUID) -> QualityRun | None:
        model = self._session.get(QualityRunModel, quality_run_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_prompt_spec(self, prompt_spec_id: UUID, limit: int) -> list[QualityRun]:
        stmt = (
            select(QualityRunModel)
            .where(QualityRunModel.prompt_spec_id == prompt_spec_id)
            .order_by(QualityRunModel.created_at.desc())
            .limit(limit)
        )
        rows = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in rows]

