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

