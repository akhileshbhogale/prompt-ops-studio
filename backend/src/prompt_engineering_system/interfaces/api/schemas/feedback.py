from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreateFeedbackEventRequest(BaseModel):
    run_id: UUID | None = None
    user_id: str | None = Field(default=None, max_length=255)
    rating: int | None = Field(default=None, ge=1, le=5)
    edit_distance: float | None = None
    correction_text: str | None = None
    decision: str | None = Field(default=None, max_length=64)
    failure_tags: list[str] = Field(default_factory=list)
    review_notes: str | None = None
    context_json: dict[str, object] = Field(default_factory=dict)


class FeedbackEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID | None
    user_id: str | None
    rating: int | None
    edit_distance: float | None
    correction_text: str | None
    decision: str | None
    context_json: dict[str, object]
    created_at: datetime


class ReviewQueueItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    run_id: UUID
    prompt_version_id: UUID
    metric_name: str
    score: float
    failure_tags: list[str]
    input_payload_json: dict[str, object]
    output_text: str | None
    created_at: datetime


class OptimizeFromFeedbackRequest(BaseModel):
    prompt_spec_id: UUID
    eval_suite_id: UUID
    candidate_count: int = Field(default=2, ge=1, le=5)
    model_provider: str | None = Field(default=None, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    params_json: dict[str, object] = Field(default_factory=dict)


class OptimizeFromFeedbackResponse(BaseModel):
    prompt_spec_id: UUID
    best_prompt_version_id: UUID
    best_score: float
    candidate_scores: dict[str, float]
    promoted: bool
    promoted_prompt_version_id: UUID | None
    feedback_count: int
    negative_feedback_count: int
    applied_min_overall_score: float
