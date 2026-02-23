from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True, slots=True)
class UseCase:
    id: UUID
    name: str
    domain: str
    objective: str
    constraints_json: dict[str, object]
    risk_tier: str
    owner_team: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class OutputSchema:
    id: UUID
    name: str
    version: str
    schema_json: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class PromptSpec:
    id: UUID
    use_case_id: UUID
    schema_id: str | None
    output_schema_id: UUID | None
    instruction_blocks: list[dict[str, object]]
    tool_policy: dict[str, object]
    rag_policy: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class PromptVersion:
    id: UUID
    prompt_spec_id: UUID
    semantic_version: str
    text_template: str
    variables: list[str]
    parent_version_id: UUID | None
    mutation_metadata: dict[str, object]
    status: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ModelRun:
    id: UUID
    prompt_version_id: UUID
    model_provider: str
    model_name: str
    params_json: dict[str, object]
    input_payload_json: dict[str, object]
    input_hash: str | None
    output_text: str | None
    tokens_in: int | None
    tokens_out: int | None
    latency_ms: int | None
    cost_usd: float | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class EvalSuite:
    id: UUID
    use_case_id: UUID
    name: str
    dataset_ref: str
    cases_json: list[dict[str, object]]
    metric_defs_json: list[dict[str, object]]
    judge_config_json: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class EvaluationRun:
    id: UUID
    eval_suite_id: UUID
    prompt_version_id: UUID
    status: str
    summary_json: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class EvalResult:
    id: UUID
    run_id: UUID
    evaluation_run_id: UUID | None
    metric_name: str
    score: float
    confidence: float | None
    failure_tags: list[str]
    judge_trace_json: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class FeedbackEvent:
    id: UUID
    run_id: UUID | None
    user_id: str | None
    rating: int | None
    edit_distance: float | None
    correction_text: str | None
    decision: str | None
    context_json: dict[str, object]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ReviewQueueItem:
    run_id: UUID
    prompt_version_id: UUID
    metric_name: str
    score: float
    failure_tags: list[str]
    input_payload_json: dict[str, object]
    output_text: str | None
    created_at: datetime


@dataclass(frozen=True, slots=True)
class QualityDirective:
    id: UUID
    use_case_id: UUID
    name: str
    version: int
    metrics_json: list[dict[str, object]]
    decision_policy_json: dict[str, object]
    judge_config_json: dict[str, object]
    optimization_strategy_map_json: dict[str, list[str]]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class QualityInputSet:
    id: UUID
    use_case_id: UUID
    name: str
    version: int
    inputs_json: list[dict[str, object]]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class QualityRun:
    id: UUID
    use_case_id: UUID
    prompt_spec_id: UUID
    prompt_version_id: UUID
    directive_id: UUID
    input_set_id: UUID
    eval_suite_id: UUID | None
    evaluation_run_id: UUID | None
    status: str
    baseline_summary_json: dict[str, object]
    recommendation: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class QualityRunCaseResult:
    id: UUID
    quality_run_id: UUID
    model_run_id: UUID | None
    case_id: str
    scenario_type: str
    input_payload_json: dict[str, object]
    output_text: str | None
    metrics_json: list[dict[str, object]]
    failure_modes_json: list[str]
    created_at: datetime


@dataclass(frozen=True, slots=True)
class QualityOptimizationRun:
    id: UUID
    quality_run_id: UUID
    source_prompt_version_id: UUID
    best_candidate_prompt_version_id: UUID
    candidate_scores_json: dict[str, float]
    applied_strategies_json: list[dict[str, object]]
    feedback_priority: str
    recommendation: str
    created_at: datetime
