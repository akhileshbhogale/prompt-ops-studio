from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class RunEvaluationRequest(BaseModel):
    eval_suite_id: UUID
    prompt_version_id: UUID
    model_provider: str | None = Field(default=None, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    params_json: dict[str, object] = Field(default_factory=dict)


class EvaluationRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    eval_suite_id: UUID
    prompt_version_id: UUID
    status: str
    summary_json: dict[str, object]
    created_at: datetime


class EvalResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    run_id: UUID
    evaluation_run_id: UUID | None
    metric_name: str
    score: float
    confidence: float | None
    failure_tags: list[str]
    judge_trace_json: dict[str, object]
    created_at: datetime

