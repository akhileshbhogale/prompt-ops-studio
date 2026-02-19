from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import FeedbackEvent, ReviewQueueItem
from prompt_engineering_system.domain.repositories import FeedbackEventRepository
from prompt_engineering_system.infrastructure.db.models import (
    EvalResultModel,
    FeedbackEventModel,
    ModelRunModel,
    PromptVersionModel,
)


def _to_entity(model: FeedbackEventModel) -> FeedbackEvent:
    return FeedbackEvent(
        id=model.id,
        run_id=model.run_id,
        user_id=model.user_id,
        rating=model.rating,
        edit_distance=float(model.edit_distance) if model.edit_distance is not None else None,
        correction_text=model.correction_text,
        decision=model.decision,
        context_json=model.context_json,
        created_at=model.created_at,
    )


class SQLAlchemyFeedbackEventRepository(FeedbackEventRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        run_id: UUID | None,
        user_id: str | None,
        rating: int | None,
        edit_distance: float | None,
        correction_text: str | None,
        decision: str | None,
        context_json: dict[str, object],
    ) -> FeedbackEvent:
        model = FeedbackEventModel(
            run_id=run_id,
            user_id=user_id,
            rating=rating,
            edit_distance=edit_distance,
            correction_text=correction_text,
            decision=decision,
            context_json=context_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, feedback_event_id: UUID) -> FeedbackEvent | None:
        model = self._session.get(FeedbackEventModel, feedback_event_id)
        if model is None:
            return None
        return _to_entity(model)

    def list(
        self,
        *,
        run_id: UUID | None,
        prompt_version_id: UUID | None,
        prompt_spec_id: UUID | None,
        decision: str | None,
        limit: int,
    ) -> list[FeedbackEvent]:
        stmt: Select[tuple[FeedbackEventModel]] = select(FeedbackEventModel)

        if prompt_version_id is not None or prompt_spec_id is not None:
            stmt = stmt.join(ModelRunModel, FeedbackEventModel.run_id == ModelRunModel.id).join(
                PromptVersionModel,
                ModelRunModel.prompt_version_id == PromptVersionModel.id,
            )
        if run_id is not None:
            stmt = stmt.where(FeedbackEventModel.run_id == run_id)
        if prompt_version_id is not None:
            stmt = stmt.where(ModelRunModel.prompt_version_id == prompt_version_id)
        if prompt_spec_id is not None:
            stmt = stmt.where(PromptVersionModel.prompt_spec_id == prompt_spec_id)
        if decision is not None:
            stmt = stmt.where(FeedbackEventModel.decision == decision)

        stmt = stmt.order_by(FeedbackEventModel.created_at.desc()).limit(limit)
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

    def list_review_queue(self, *, min_score: float, limit: int) -> list[ReviewQueueItem]:
        stmt = (
            select(
                EvalResultModel.run_id,
                ModelRunModel.prompt_version_id,
                EvalResultModel.metric_name,
                EvalResultModel.score,
                EvalResultModel.failure_tags,
                ModelRunModel.input_payload_json,
                ModelRunModel.output_text,
                EvalResultModel.created_at,
            )
            .join(ModelRunModel, EvalResultModel.run_id == ModelRunModel.id)
            .outerjoin(FeedbackEventModel, FeedbackEventModel.run_id == EvalResultModel.run_id)
            .where(EvalResultModel.score < min_score)
            .where(FeedbackEventModel.id.is_(None))
            .order_by(EvalResultModel.score.asc(), EvalResultModel.created_at.desc())
            .limit(limit)
        )
        rows = self._session.execute(stmt).all()
        return [
            ReviewQueueItem(
                run_id=row.run_id,
                prompt_version_id=row.prompt_version_id,
                metric_name=row.metric_name,
                score=float(row.score),
                failure_tags=row.failure_tags or [],
                input_payload_json=row.input_payload_json or {},
                output_text=row.output_text,
                created_at=row.created_at,
            )
            for row in rows
        ]
