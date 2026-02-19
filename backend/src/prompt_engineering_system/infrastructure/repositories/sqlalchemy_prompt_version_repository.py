from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import PromptVersion
from prompt_engineering_system.domain.repositories import PromptVersionRepository
from prompt_engineering_system.infrastructure.db.models import PromptVersionModel


def _to_entity(model: PromptVersionModel) -> PromptVersion:
    return PromptVersion(
        id=model.id,
        prompt_spec_id=model.prompt_spec_id,
        semantic_version=model.semantic_version,
        text_template=model.text_template,
        variables=model.variables,
        parent_version_id=model.parent_version_id,
        mutation_metadata=model.mutation_metadata,
        status=model.status,
        created_at=model.created_at,
    )


class SQLAlchemyPromptVersionRepository(PromptVersionRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        prompt_spec_id: UUID,
        semantic_version: str,
        text_template: str,
        variables: list[str],
        parent_version_id: UUID | None,
        mutation_metadata: dict[str, object],
        status: str,
    ) -> PromptVersion:
        model = PromptVersionModel(
            prompt_spec_id=prompt_spec_id,
            semantic_version=semantic_version,
            text_template=text_template,
            variables=variables,
            parent_version_id=parent_version_id,
            mutation_metadata=mutation_metadata,
            status=status,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, prompt_version_id: UUID) -> PromptVersion | None:
        model = self._session.get(PromptVersionModel, prompt_version_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_prompt_spec(self, prompt_spec_id: UUID) -> list[PromptVersion]:
        stmt = (
            select(PromptVersionModel)
            .where(PromptVersionModel.prompt_spec_id == prompt_spec_id)
            .order_by(PromptVersionModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]

    def get_latest_by_prompt_spec(self, prompt_spec_id: UUID) -> PromptVersion | None:
        stmt = (
            select(PromptVersionModel)
            .where(PromptVersionModel.prompt_spec_id == prompt_spec_id)
            .order_by(PromptVersionModel.created_at.desc())
            .limit(1)
        )
        model = self._session.execute(stmt).scalars().first()
        if model is None:
            return None
        return _to_entity(model)

    def update_status(self, *, prompt_version_id: UUID, status: str) -> PromptVersion | None:
        model = self._session.get(PromptVersionModel, prompt_version_id)
        if model is None:
            return None
        model.status = status
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)
