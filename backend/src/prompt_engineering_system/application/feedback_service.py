from uuid import UUID

from prompt_engineering_system.application.errors import EntityNotFoundError, ValidationError
from prompt_engineering_system.domain.entities import FeedbackEvent, ReviewQueueItem
from prompt_engineering_system.domain.repositories import FeedbackEventRepository, ModelRunRepository


class FeedbackService:
    def __init__(
        self,
        *,
        feedback_repository: FeedbackEventRepository,
        model_run_repository: ModelRunRepository,
    ) -> None:
        self._feedback_repository = feedback_repository
        self._model_run_repository = model_run_repository

    def create_feedback(
        self,
        *,
        run_id: UUID | None,
        user_id: str | None,
        rating: int | None,
        edit_distance: float | None,
        correction_text: str | None,
        decision: str | None,
        context_json: dict[str, object] | None,
    ) -> FeedbackEvent:
        if run_id is not None and self._model_run_repository.get_by_id(run_id) is None:
            raise EntityNotFoundError("Model run not found")
        if rating is not None and (rating < 1 or rating > 5):
            raise ValidationError("Rating must be between 1 and 5")
        return self._feedback_repository.create(
            run_id=run_id,
            user_id=user_id,
            rating=rating,
            edit_distance=edit_distance,
            correction_text=correction_text,
            decision=decision,
            context_json=context_json or {},
        )

    def get_feedback(self, feedback_event_id: UUID) -> FeedbackEvent | None:
        return self._feedback_repository.get_by_id(feedback_event_id)

    def list_feedback(
        self,
        *,
        run_id: UUID | None,
        prompt_version_id: UUID | None,
        prompt_spec_id: UUID | None,
        decision: str | None,
        limit: int,
    ) -> list[FeedbackEvent]:
        return self._feedback_repository.list(
            run_id=run_id,
            prompt_version_id=prompt_version_id,
            prompt_spec_id=prompt_spec_id,
            decision=decision,
            limit=limit,
        )

    def get_review_queue(self, *, min_score: float, limit: int) -> list[ReviewQueueItem]:
        return self._feedback_repository.list_review_queue(min_score=min_score, limit=limit)

