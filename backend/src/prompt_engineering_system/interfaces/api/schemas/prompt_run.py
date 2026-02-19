from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ExecutePromptRunRequest(BaseModel):
    prompt_version_id: UUID
    inputs: dict[str, object] = Field(default_factory=dict)
    model_provider: str | None = Field(default=None, max_length=64)
    model_name: str | None = Field(default=None, max_length=128)
    params_json: dict[str, object] = Field(default_factory=dict)


class PromptRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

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
