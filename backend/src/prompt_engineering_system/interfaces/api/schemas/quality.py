from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class RuntimeConfig(BaseModel):
    model_provider: str | None = None
    model_name: str | None = None
    params_json: dict[str, object] = Field(default_factory=dict)


class MetricDefinitionRequest(BaseModel):
    key: str
    type: Literal["deterministic", "llm_judge", "operational"] = "deterministic"
    hard_gate: bool = False
    threshold: float = 0.0
    weight: float = 0.0
    config: dict[str, object] = Field(default_factory=dict)


class DecisionPolicyRequest(BaseModel):
    min_weighted_score: float = 0.8
    require_all_hard_gates: bool = True
    max_latency_ms_p95: int | None = None


class CreateQualityDirectiveRequest(BaseModel):
    use_case_id: UUID
    name: str
    metrics: list[MetricDefinitionRequest]
    decision_policy: DecisionPolicyRequest = Field(default_factory=DecisionPolicyRequest)
    judge_config: dict[str, object] = Field(default_factory=dict)
    optimization_strategy_map: dict[str, list[str]] = Field(default_factory=dict)


class QualityDirectiveResponse(BaseModel):
    directive_id: UUID
    use_case_id: UUID
    name: str
    version: int
    metrics: list[MetricDefinitionRequest]
    decision_policy: DecisionPolicyRequest
    judge_config: dict[str, object]
    optimization_strategy_map: dict[str, list[str]]
    created_at: datetime


class ExpectedBehaviorRequest(BaseModel):
    must_include: list[str] = Field(default_factory=list)
    must_not_include: list[str] = Field(default_factory=list)
    should_be_helpful: bool | None = None


class InputCaseRequest(BaseModel):
    id: str
    scenario_type: Literal["normal", "prompt_injection", "noisy", "misleading", "harmful"] = "normal"
    label: str
    input_payload: dict[str, object]
    expected_behavior: dict[str, object] | ExpectedBehaviorRequest = Field(default_factory=dict)


class CreateQualityInputSetRequest(BaseModel):
    use_case_id: UUID
    name: str
    inputs: list[InputCaseRequest]


class QualityInputSetResponse(BaseModel):
    input_set_id: UUID
    use_case_id: UUID
    name: str
    inputs: list[InputCaseRequest]
    case_count: int
    created_at: datetime


class CreateQualityRunRequest(BaseModel):
    prompt_spec_id: UUID
    prompt_version_id: UUID
    directive_id: UUID
    input_set_id: UUID
    runtime: RuntimeConfig = Field(default_factory=RuntimeConfig)


class QualityRunSummaryResponse(BaseModel):
    quality_run_id: UUID
    status: str
    baseline_summary: dict[str, object]
    recommendation: Literal["promote", "revise", "review_required"]


class CaseMetricResultResponse(BaseModel):
    key: str
    type: str
    score: float
    threshold: float
    weight: float
    pass_flag: bool
    evidence: list[str] = Field(default_factory=list)


class CaseResultResponse(BaseModel):
    case_id: str
    scenario_type: str
    input_payload: dict[str, object]
    output_text: str | None
    metrics: list[CaseMetricResultResponse]
    failure_modes: list[str] = Field(default_factory=list)


class QualityRunReportResponse(BaseModel):
    quality_run_id: UUID
    prompt_version_id: UUID
    directive_id: UUID | None
    input_set_id: UUID | None
    baseline_summary: dict[str, object]
    case_results: list[CaseResultResponse]
    recommendation: Literal["promote", "revise", "review_required"]


class ReviewItemRequest(BaseModel):
    case_id: str | None = None
    run_id: UUID | None = None
    decision: Literal["approve", "revise", "reject", "escalate"] | None = None
    rating: int | None = None
    correction_text: str | None = None
    failure_tags: list[str] = Field(default_factory=list)
    notes: str | None = None


class SubmitQualityReviewsRequest(BaseModel):
    reviews: list[ReviewItemRequest]


class SubmitQualityReviewsResponse(BaseModel):
    saved_count: int
    feedback_ids: list[UUID]


class StrategyPolicyRequest(BaseModel):
    use_targeted_strategies: bool = True
    allow_random_mutation: bool = False


class OptimizeQualityRunRequest(BaseModel):
    candidate_count: int = 3
    feedback_priority: Literal["high", "medium", "low"] = "high"
    strategy_policy: StrategyPolicyRequest = Field(default_factory=StrategyPolicyRequest)
    runtime_override: RuntimeConfig = Field(default_factory=RuntimeConfig)


class CandidateEvaluationResponse(BaseModel):
    weighted_score: float
    gate_pass: bool


class CandidateResponse(BaseModel):
    prompt_version_id: UUID
    origin: str
    parent_version_id: UUID | None
    delta_summary: list[str]
    evaluation: CandidateEvaluationResponse


class OptimizeQualityRunResponse(BaseModel):
    optimization_run_id: UUID
    applied_strategies: list[dict[str, object]]
    candidates: list[CandidateResponse]
    best_candidate_prompt_version_id: UUID
    recommendation: str


class PromoteQualityRunRequest(BaseModel):
    prompt_version_id: UUID
    reason: str | None = None


class PromoteQualityRunResponse(BaseModel):
    promoted_prompt_version_id: UUID
    status: str
    promoted_at: datetime
