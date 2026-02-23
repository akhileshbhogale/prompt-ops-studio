from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from prompt_engineering_system.application.errors import EntityNotFoundError, ValidationError
from prompt_engineering_system.application.services.feedback_service import FeedbackService
from prompt_engineering_system.interfaces.api.deps import get_feedback_service
from prompt_engineering_system.interfaces.api.routes._deprecation import set_deprecation_headers
from prompt_engineering_system.interfaces.api.schemas.feedback import (
    CreateFeedbackEventRequest,
    FeedbackEventResponse,
)

router = APIRouter(prefix="/feedback-events", tags=["feedback-events"])


@router.post("", response_model=FeedbackEventResponse, status_code=status.HTTP_201_CREATED)
def create_feedback_event(
    payload: CreateFeedbackEventRequest,
    response: Response,
    service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackEventResponse:
    set_deprecation_headers(response, replacement="/quality/runs/{quality_run_id}/reviews")
    context = dict(payload.context_json)
    if payload.failure_tags:
        context["failure_tags"] = payload.failure_tags
    if payload.review_notes:
        context["review_notes"] = payload.review_notes
    try:
        item = service.create_feedback(
            run_id=payload.run_id,
            user_id=payload.user_id,
            rating=payload.rating,
            edit_distance=payload.edit_distance,
            correction_text=payload.correction_text,
            decision=payload.decision,
            context_json=context,
        )
    except EntityNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return FeedbackEventResponse.model_validate(item)


@router.get("/{feedback_event_id}", response_model=FeedbackEventResponse)
def get_feedback_event(
    feedback_event_id: UUID,
    service: FeedbackService = Depends(get_feedback_service),
) -> FeedbackEventResponse:
    item = service.get_feedback(feedback_event_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback event not found")
    return FeedbackEventResponse.model_validate(item)


@router.get("", response_model=list[FeedbackEventResponse])
def list_feedback_events(
    run_id: UUID | None = None,
    prompt_version_id: UUID | None = None,
    prompt_spec_id: UUID | None = None,
    decision: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
    service: FeedbackService = Depends(get_feedback_service),
) -> list[FeedbackEventResponse]:
    items = service.list_feedback(
        run_id=run_id,
        prompt_version_id=prompt_version_id,
        prompt_spec_id=prompt_spec_id,
        decision=decision,
        limit=limit,
    )
    return [FeedbackEventResponse.model_validate(item) for item in items]
