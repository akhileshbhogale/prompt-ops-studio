from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import ModelRun
from prompt_engineering_system.domain.repositories import ModelRunRepository
from prompt_engineering_system.infrastructure.db.models import ModelRunModel


def _to_entity(model: ModelRunModel) -> ModelRun:
    return ModelRun(
        id=model.id,
        prompt_version_id=model.prompt_version_id,
        model_provider=model.model_provider,
        model_name=model.model_name,
        params_json=model.params_json,
        input_payload_json=model.input_payload_json,
        input_hash=model.input_hash,
        output_text=model.output_text,
        tokens_in=model.tokens_in,
        tokens_out=model.tokens_out,
        latency_ms=model.latency_ms,
        cost_usd=float(model.cost_usd) if model.cost_usd is not None else None,
        created_at=model.created_at,
    )


class SQLAlchemyModelRunRepository(ModelRunRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        prompt_version_id: UUID,
        model_provider: str,
        model_name: str,
        params_json: dict[str, object],
        input_payload_json: dict[str, object],
        input_hash: str | None,
        output_text: str | None,
        tokens_in: int | None,
        tokens_out: int | None,
        latency_ms: int | None,
        cost_usd: float | None,
    ) -> ModelRun:
        model = ModelRunModel(
            prompt_version_id=prompt_version_id,
            model_provider=model_provider,
            model_name=model_name,
            params_json=params_json,
            input_payload_json=input_payload_json,
            input_hash=input_hash,
            output_text=output_text,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            latency_ms=latency_ms,
            cost_usd=cost_usd,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def get_by_id(self, model_run_id: UUID) -> ModelRun | None:
        model = self._session.get(ModelRunModel, model_run_id)
        if model is None:
            return None
        return _to_entity(model)

    def list_by_prompt_version(self, prompt_version_id: UUID) -> list[ModelRun]:
        stmt = (
            select(ModelRunModel)
            .where(ModelRunModel.prompt_version_id == prompt_version_id)
            .order_by(ModelRunModel.created_at.desc())
        )
        results = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in results]
