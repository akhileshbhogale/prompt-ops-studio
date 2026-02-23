from uuid import UUID

from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import QualityOptimizationRun
from prompt_engineering_system.domain.repositories import QualityOptimizationRunRepository
from prompt_engineering_system.infrastructure.db.models import QualityOptimizationRunModel


def _to_entity(model: QualityOptimizationRunModel) -> QualityOptimizationRun:
    return QualityOptimizationRun(
        id=model.id,
        quality_run_id=model.quality_run_id,
        source_prompt_version_id=model.source_prompt_version_id,
        best_candidate_prompt_version_id=model.best_candidate_prompt_version_id,
        candidate_scores_json=model.candidate_scores_json,
        applied_strategies_json=model.applied_strategies_json,
        feedback_priority=model.feedback_priority,
        recommendation=model.recommendation,
        created_at=model.created_at,
    )


class SQLAlchemyQualityOptimizationRunRepository(QualityOptimizationRunRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        quality_run_id: UUID,
        source_prompt_version_id: UUID,
        best_candidate_prompt_version_id: UUID,
        candidate_scores_json: dict[str, float],
        applied_strategies_json: list[dict[str, object]],
        feedback_priority: str,
        recommendation: str,
    ) -> QualityOptimizationRun:
        model = QualityOptimizationRunModel(
            quality_run_id=quality_run_id,
            source_prompt_version_id=source_prompt_version_id,
            best_candidate_prompt_version_id=best_candidate_prompt_version_id,
            candidate_scores_json=candidate_scores_json,
            applied_strategies_json=applied_strategies_json,
            feedback_priority=feedback_priority,
            recommendation=recommendation,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, optimization_run_id: UUID) -> QualityOptimizationRun | None:
        model = self._session.get(QualityOptimizationRunModel, optimization_run_id)
        if model is None:
            return None
        return _to_entity(model)
