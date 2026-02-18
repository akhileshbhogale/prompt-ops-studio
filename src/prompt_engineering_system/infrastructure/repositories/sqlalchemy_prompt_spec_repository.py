from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import PromptSpec
from prompt_engineering_system.domain.repositories import PromptSpecRepository
from prompt_engineering_system.infrastructure.db.models import PromptSpecModel


def _to_entity(model: PromptSpecModel) -> PromptSpec:
    return PromptSpec(
        id=model.id,
        use_case_id=model.use_case_id,
        schema_id=model.schema_id,
        output_schema_id=model.output_schema_id,
        instruction_blocks=model.instruction_blocks,
        tool_policy=model.tool_policy,
        rag_policy=model.rag_policy,
        created_at=model.created_at,
    )


class SQLAlchemyPromptSpecRepository(PromptSpecRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        use_case_id: UUID,
        schema_id: str | None,
        output_schema_id: UUID | None,
        instruction_blocks: list[dict[str, object]],
        tool_policy: dict[str, object],
        rag_policy: dict[str, object],
    ) -> PromptSpec:
        model = PromptSpecModel(
            use_case_id=use_case_id,
            schema_id=schema_id,
            output_schema_id=output_schema_id,
            instruction_blocks=instruction_blocks,
            tool_policy=tool_policy,
            rag_policy=rag_policy,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, prompt_spec_id: UUID) -> PromptSpec | None:
        model = self._session.get(PromptSpecModel, prompt_spec_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_use_case(self, use_case_id: UUID) -> list[PromptSpec]:
        stmt = (
            select(PromptSpecModel)
            .where(PromptSpecModel.use_case_id == use_case_id)
            .order_by(PromptSpecModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]
