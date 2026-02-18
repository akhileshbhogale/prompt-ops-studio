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

