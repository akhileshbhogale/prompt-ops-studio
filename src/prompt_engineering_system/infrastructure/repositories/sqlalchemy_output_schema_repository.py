from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import OutputSchema
from prompt_engineering_system.domain.repositories import OutputSchemaRepository
from prompt_engineering_system.infrastructure.db.models import OutputSchemaModel


def _to_entity(model: OutputSchemaModel) -> OutputSchema:
    return OutputSchema(
        id=model.id,
        name=model.name,
        version=model.version,
        schema_json=model.schema_json,
        created_at=model.created_at,
    )


class SQLAlchemyOutputSchemaRepository(OutputSchemaRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(self, *, name: str, version: str, schema_json: dict[str, object]) -> OutputSchema:
        model = OutputSchemaModel(name=name, version=version, schema_json=schema_json)
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, output_schema_id: UUID) -> OutputSchema | None:
        model = self._session.get(OutputSchemaModel, output_schema_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_all(self) -> list[OutputSchema]:
        stmt = select(OutputSchemaModel).order_by(OutputSchemaModel.created_at.desc())
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

