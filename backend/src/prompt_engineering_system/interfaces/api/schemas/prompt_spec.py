from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreatePromptSpecRequest(BaseModel):
    use_case_id: UUID
    schema_id: str | None = Field(default=None, max_length=255)
    output_schema_id: UUID | None = None
    instruction_blocks: list[dict[str, object]] = Field(default_factory=list)
    tool_policy: dict[str, object] = Field(default_factory=dict)
    rag_policy: dict[str, object] = Field(default_factory=dict)


class PromptSpecResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    use_case_id: UUID
    schema_id: str | None
    output_schema_id: UUID | None
    instruction_blocks: list[dict[str, object]]
    tool_policy: dict[str, object]
    rag_policy: dict[str, object]
    created_at: datetime

