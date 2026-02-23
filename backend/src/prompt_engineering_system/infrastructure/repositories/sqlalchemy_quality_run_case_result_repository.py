from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from prompt_engineering_system.domain.entities import QualityRunCaseResult
from prompt_engineering_system.domain.repositories import QualityRunCaseResultRepository
from prompt_engineering_system.infrastructure.db.models import QualityRunCaseResultModel


def _to_entity(model: QualityRunCaseResultModel) -> QualityRunCaseResult:
    return QualityRunCaseResult(
        id=model.id,
        quality_run_id=model.quality_run_id,
        model_run_id=model.model_run_id,
        case_id=model.case_id,
        scenario_type=model.scenario_type,
        input_payload_json=model.input_payload_json,
        output_text=model.output_text,
        metrics_json=model.metrics_json,
        failure_modes_json=model.failure_modes_json,
        created_at=model.created_at,
    )


class SQLAlchemyQualityRunCaseResultRepository(QualityRunCaseResultRepository):
    def __init__(self, session: Session) -> None:
        self._session = session

    def create(
        self,
        *,
        quality_run_id: UUID,
        model_run_id: UUID | None,
        case_id: str,
        scenario_type: str,
        input_payload_json: dict[str, object],
        output_text: str | None,
        metrics_json: list[dict[str, object]],
        failure_modes_json: list[str],
    ) -> QualityRunCaseResult:
        model = QualityRunCaseResultModel(
            quality_run_id=quality_run_id,
            model_run_id=model_run_id,
            case_id=case_id,
            scenario_type=scenario_type,
            input_payload_json=input_payload_json,
            output_text=output_text,
            metrics_json=metrics_json,
            failure_modes_json=failure_modes_json,
        )
        self._session.add(model)
        self._session.commit()
        self._session.refresh(model)
        return _to_entity(model)

    def list_by_quality_run(self, quality_run_id: UUID) -> list[QualityRunCaseResult]:
        stmt = (
            select(QualityRunCaseResultModel)
            .where(QualityRunCaseResultModel.quality_run_id == quality_run_id)
            .order_by(QualityRunCaseResultModel.created_at.asc())
        )
        rows = self._session.execute(stmt).scalars().all()
        return [_to_entity(item) for item in rows]

