from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class CreateEvalSuiteRequest(BaseModel):
    use_case_id: UUID
    name: str = Field(min_length=1, max_length=255)
    dataset_ref: str = Field(min_length=1)
    cases_json: list[dict[str, object]] = Field(default_factory=list)
    metric_defs_json: list[dict[str, object]] = Field(default_factory=list)
    judge_config_json: dict[str, object] = Field(default_factory=dict)


class EvalSuiteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    use_case_id: UUID
    name: str
    dataset_ref: str
    cases_json: list[dict[str, object]]
    metric_defs_json: list[dict[str, object]]
    judge_config_json: dict[str, object]
    created_at: datetime

