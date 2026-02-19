from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError
from prompt_engineering_system.domain.repositories import (
    EvalSuiteRepository,
    EvaluationRunRepository,
    FeedbackEventRepository,
    ModelRunRepository,
    PromptSpecRepository,
    PromptVersionRepository,
    UseCaseRepository,
)


class WorkspaceService:
    def __init__(
        self,
        *,
        use_case_repository: UseCaseRepository,
        prompt_spec_repository: PromptSpecRepository,
        prompt_version_repository: PromptVersionRepository,
        model_run_repository: ModelRunRepository,
        eval_suite_repository: EvalSuiteRepository,
        evaluation_run_repository: EvaluationRunRepository,
        feedback_repository: FeedbackEventRepository,
    ) -> None:
        self._use_case_repository = use_case_repository
        self._prompt_spec_repository = prompt_spec_repository
        self._prompt_version_repository = prompt_version_repository
        self._model_run_repository = model_run_repository
        self._eval_suite_repository = eval_suite_repository
        self._evaluation_run_repository = evaluation_run_repository
        self._feedback_repository = feedback_repository

    def get_workspace(self, use_case_id: UUID) -> dict[str, object]:
        use_case = self._use_case_repository.get_by_id(use_case_id)
        if use_case is None:
            raise EntityNotFoundError("Use case not found")

        prompt_specs = self._prompt_spec_repository.list_by_use_case(use_case_id)
        latest_prompt_spec = prompt_specs[0] if prompt_specs else None
        latest_prompt_version = (
            self._prompt_version_repository.get_latest_by_prompt_spec(latest_prompt_spec.id)
            if latest_prompt_spec is not None
            else None
        )
        latest_prompt_runs = (
            self._model_run_repository.list_by_prompt_version(latest_prompt_version.id)
            if latest_prompt_version is not None
            else []
        )
        latest_model_run = (
            latest_prompt_runs[0] if latest_prompt_runs else None
        )

        eval_suites = self._eval_suite_repository.list_by_use_case(use_case_id)
        latest_eval_suite = eval_suites[0] if eval_suites else None
        latest_eval_runs = (
            self._evaluation_run_repository.list_by_eval_suite(latest_eval_suite.id)
            if latest_eval_suite is not None
            else []
        )
        latest_evaluation_run = (
            latest_eval_runs[0] if latest_eval_runs else None
        )

        prompt_version_ids: set[UUID] = set()
        for spec in prompt_specs:
            for version in self._prompt_version_repository.list_by_prompt_spec(spec.id):
                prompt_version_ids.add(version.id)

        queue_items = self._feedback_repository.list_review_queue(min_score=0.75, limit=500)
        review_queue_size = len(
            [item for item in queue_items if item.prompt_version_id in prompt_version_ids]
        )

        feedback_events = (
            self._feedback_repository.list(
                run_id=None,
                prompt_version_id=None,
                prompt_spec_id=latest_prompt_spec.id,
                decision=None,
                limit=500,
            )
            if latest_prompt_spec is not None
            else []
        )
        decision_counts = {"approve": 0, "revise": 0, "reject": 0, "escalate": 0}
        for item in feedback_events:
            decision = (item.decision or "").lower()
            if decision in decision_counts:
                decision_counts[decision] += 1

        return {
            "use_case": use_case,
            "latest_prompt_spec": latest_prompt_spec,
            "latest_prompt_version": latest_prompt_version,
            "latest_model_run": latest_model_run,
            "latest_eval_suite": latest_eval_suite,
            "latest_evaluation_run": latest_evaluation_run,
            "review_queue_size": review_queue_size,
            "feedback_summary": {
                "total": len(feedback_events),
                "approve": decision_counts["approve"],
                "revise": decision_counts["revise"],
                "reject": decision_counts["reject"],
                "escalate": decision_counts["escalate"],
            },
        }
