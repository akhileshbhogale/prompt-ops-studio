from uuid import UUID

from prompt_engineering_system.application.errors import ValidationError
from prompt_engineering_system.application.services.feedback_service import FeedbackService
from prompt_engineering_system.application.services.prompt_workflow_service import PromptWorkflowService
from prompt_engineering_system.domain.entities import ReviewQueueItem


class HITLService:
    def __init__(
        self,
        *,
        feedback_service: FeedbackService,
        prompt_workflow_service: PromptWorkflowService,
    ) -> None:
        self._feedback_service = feedback_service
        self._prompt_workflow_service = prompt_workflow_service

    def get_review_queue(self, *, min_score: float, limit: int) -> list[ReviewQueueItem]:
        return self._feedback_service.get_review_queue(min_score=min_score, limit=limit)

    def optimize_from_feedback(
        self,
        *,
        prompt_spec_id: UUID,
        eval_suite_id: UUID,
        candidate_count: int,
        model_provider: str | None,
        model_name: str | None,
        params_json: dict[str, object] | None,
    ) -> dict[str, object]:
        items = self._feedback_service.list_feedback(
            run_id=None,
            prompt_version_id=None,
            prompt_spec_id=prompt_spec_id,
            decision=None,
            limit=200,
        )
        if not items:
            raise ValidationError("No feedback events found for prompt spec")

        negatives = [
            item
            for item in items
            if (item.decision or "").lower() in {"reject", "revise", "escalate"}
            or (item.rating is not None and item.rating <= 2)
        ]
        if not negatives:
            raise ValidationError("No negative feedback signals found to optimize from")

        average_rating = (
            sum(item.rating for item in items if item.rating is not None)
            / len([item for item in items if item.rating is not None])
            if any(item.rating is not None for item in items)
            else 3.0
        )
        # Lower threshold if rating trend is weak, increase when stronger.
        min_score = max(0.4, min(0.9, 0.55 + ((average_rating - 1.0) / 4.0) * 0.3))

        result = self._prompt_workflow_service.optimize_prompt(
            prompt_spec_id=prompt_spec_id,
            eval_suite_id=eval_suite_id,
            base_prompt_version_id=None,
            candidate_count=max(1, min(5, candidate_count)),
            min_overall_score=min_score,
            model_provider=model_provider,
            model_name=model_name,
            params_json=params_json or {},
        )
        result["feedback_count"] = len(items)
        result["negative_feedback_count"] = len(negatives)
        result["applied_min_overall_score"] = min_score
        return result
