from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import QualityInputSet
from prompt_engineering_system.domain.repositories import QualityInputSetRepository
from prompt_engineering_system.infrastructure.db.models import QualityInputSetModel


def _to_entity(model: QualityInputSetModel) -> QualityInputSet:
    return QualityInputSet(
        id=model.id,
        use_case_id=model.use_case_id,
        name=model.name,
        version=model.version,
        inputs_json=model.inputs_json,
        created_at=model.created_at,
    )


class SQLAlchemyQualityInputSetRepository(QualityInputSetRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        use_case_id: UUID,
        name: str,
        version: int,
        inputs_json: list[dict[str, object]],
    ) -> QualityInputSet:
        model = QualityInputSetModel(
            use_case_id=use_case_id,
            name=name,
            version=version,
            inputs_json=inputs_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, input_set_id: UUID) -> QualityInputSet | None:
        model = self._session.get(QualityInputSetModel, input_set_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_use_case(self, use_case_id: UUID) -> list[QualityInputSet]:
        stmt = (
            select(QualityInputSetModel)
            .where(QualityInputSetModel.use_case_id == use_case_id)
            .order_by(QualityInputSetModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

