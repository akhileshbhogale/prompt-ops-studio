from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreateUseCaseRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    domain: str = Field(min_length=1, max_length=128)
    objective: str = Field(min_length=1)
    constraints_json: dict[str, object] = Field(default_factory=dict)
    risk_tier: str = Field(default="medium", min_length=1, max_length=64)
    owner_team: str | None = Field(default=None, max_length=128)


class UseCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    domain: str
    objective: str
    constraints_json: dict[str, object]
    risk_tier: str
    owner_team: str | None
    created_at: datetime


class PromptSpecSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    use_case_id: UUID
    output_schema_id: UUID | None
    created_at: datetime


class PromptVersionSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prompt_spec_id: UUID
    semantic_version: str
    status: str
    created_at: datetime


class ModelRunSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prompt_version_id: UUID
    model_provider: str
    model_name: str
    input_payload_json: dict[str, object]
    output_text: str | None
    created_at: datetime


class EvalSuiteSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    use_case_id: UUID
    name: str
    created_at: datetime


class EvaluationRunSnapshotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    eval_suite_id: UUID
    prompt_version_id: UUID
    status: str
    summary_json: dict[str, object]
    created_at: datetime


class FeedbackSummaryResponse(BaseModel):
    total: int
    approve: int
    revise: int
    reject: int
    escalate: int


class WorkspaceSnapshotResponse(BaseModel):
    use_case: UseCaseResponse
    latest_prompt_spec: PromptSpecSnapshotResponse | None
    latest_prompt_version: PromptVersionSnapshotResponse | None
    latest_model_run: ModelRunSnapshotResponse | None
    latest_eval_suite: EvalSuiteSnapshotResponse | None
    latest_evaluation_run: EvaluationRunSnapshotResponse | None
    review_queue_size: int
    feedback_summary: FeedbackSummaryResponse
