from uuid import UUID

from pydantic import BaseModel, Field


class GeneratePromptWorkflowRequest(BaseModel):
    use_case_id: UUID
    schema_id: str | None = Field(default=None, max_length=255)
    output_schema_id: UUID | None = None


class GeneratePromptWorkflowResponse(BaseModel):
    use_case_id: UUID
    prompt_spec_id: UUID
    prompt_version_id: UUID
    generated_template: str
    generated_variables: list[str]


class OptimizePromptWorkflowRequest(BaseModel):
    prompt_spec_id: UUID
    eval_suite_id: UUID
    base_prompt_version_id: UUID | None = None
    candidate_count: int = Field(default=2, ge=1, le=5)
    min_overall_score: float = Field(default=0.7, ge=0.0, le=1.0)
    model_provider: str | None = Field(default=None, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    params_json: dict[str, object] = Field(default_factory=dict)


class OptimizePromptWorkflowResponse(BaseModel):
    prompt_spec_id: UUID
    best_prompt_version_id: UUID
    best_score: float
    candidate_scores: dict[str, float]
    promoted: bool
    promoted_prompt_version_id: UUID | None

