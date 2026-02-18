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
    input_hash: str | None
    output_text: str | None
    tokens_in: int | None
    tokens_out: int | None
    latency_ms: int | None
    cost_usd: float | None
    created_at: datetime
