from uuid import UUID

from prompt_engineering_system.domain.entities import QualityOptimizationRun
from prompt_engineering_system.domain.repositories import QualityOptimizationRunRepository


class QualityOptimizationRunService:
    def __init__(
        self,
        *,
        quality_optimization_run_repository: QualityOptimizationRunRepository,
    ) -> None:
        self._quality_optimization_run_repository = quality_optimization_run_repository

    def create_optimization_run(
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
        return self._quality_optimization_run_repository.create(
            quality_run_id=quality_run_id,
            source_prompt_version_id=source_prompt_version_id,
            best_candidate_prompt_version_id=best_candidate_prompt_version_id,
            candidate_scores_json=candidate_scores_json,
            applied_strategies_json=applied_strategies_json,
            feedback_priority=feedback_priority,
            recommendation=recommendation,
        )
