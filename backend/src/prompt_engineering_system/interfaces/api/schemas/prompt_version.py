from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreatePromptVersionRequest(BaseModel):
    prompt_spec_id: UUID
    semantic_version: str = Field(min_length=1, max_length=64)
    text_template: str = Field(min_length=1)
    variables: list[str] | None = None
    parent_version_id: UUID | None = None
    mutation_metadata: dict[str, object] = Field(default_factory=dict)
    status: str = Field(default="draft", min_length=1, max_length=64)


class UpdatePromptVersionStatusRequest(BaseModel):
    status: str = Field(min_length=1, max_length=64)


class RenderPromptRequest(BaseModel):
    inputs: dict[str, object] = Field(default_factory=dict)


class RenderPromptResponse(BaseModel):
    rendered_prompt: str


class ValidateStructuredOutputRequest(BaseModel):
    output_payload: dict[str, object] = Field(default_factory=dict)


class ValidateStructuredOutputResponse(BaseModel):
    valid: bool


class PromptVersionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    prompt_spec_id: UUID
    semantic_version: str
    text_template: str
    variables: list[str]
    parent_version_id: UUID | None
    mutation_metadata: dict[str, object]
    status: str
    created_at: datetime
